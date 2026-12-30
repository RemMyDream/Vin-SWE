"""Local clinic agent: a Qwen model on this machine + tools that call the clinic API.

Normally started by ./start.sh (or start.bat), which also starts the model server and the
backend. To run it by hand against servers that are already up:
    .venv/bin/python agent.py                     # chat in the terminal
    .venv/bin/python agent.py -q "question"       # one question, then exit
"""

from __future__ import annotations

import argparse
import ast
import json
import os
import sys
from datetime import date, timedelta
from pathlib import Path

from openai import OpenAI

from clinic_tools import TOOLS, WRITE_TOOLS, ClinicAPI

HERE = Path(__file__).resolve().parent
CHAT_PY = HERE.parent / "backend" / "app" / "routers" / "chat.py"
KNOWLEDGE_DIR = HERE / "knowledge"
# The whole folder goes into the prompt, so keep it short: llama.cpp runs with an
# 8k-token context.
KNOWLEDGE_LIMIT = 6000  # characters
# English and Vietnamese names, so the date table works for questions in either language.
WEEKDAYS = [("Monday", "Thứ Hai"), ("Tuesday", "Thứ Ba"), ("Wednesday", "Thứ Tư"),
            ("Thursday", "Thứ Năm"), ("Friday", "Thứ Sáu"), ("Saturday", "Thứ Bảy"),
            ("Sunday", "Chủ Nhật")]

AGENT_RULES = """
Rules for the agent:
- Doctors, clinic locations, free time slots and appointments: always look them up with a tool. Never guess.
- Never ask the user for a doctor_id. When they name a doctor, call list_doctors yourself to get the id.
- When the user has given a doctor, a day and a time: call find_free_slots to check that the time is
  free, then call book_appointment right away. The program asks the user to confirm (y/N) before
  booking, so do not ask "do you agree?" in your reply.
- Do not diagnose. Give general advice only and recommend seeing a doctor. For danger signs (trouble
  breathing, severe chest pain, seizures, fainting) tell them to call the emergency number 115
  (only 115) or go to the emergency room now.
- Free time slots come from find_free_slots. Keep the tool's morning / afternoon grouping.
- If a tool returns an error, tell the user plainly. Never make up a result.
- Keep answers short.
"""

# Last line of the prompt: the backend prompt above says "answer in Vietnamese",
# and the model follows whichever language rule comes last.
LANGUAGE_RULE = ("\n\nLanguage: always reply in the language of the user's latest message. "
                 "An English question gets an English answer; a Vietnamese question gets a "
                 "Vietnamese answer. This overrides any earlier rule about the reply language.")


def clinic_prompt() -> str:
    """Reuse SYSTEM_PROMPT_PUBLIC from the backend so clinic info lives in one place."""
    try:
        tree = ast.parse(CHAT_PY.read_text(encoding="utf-8"))
        for node in tree.body:
            if isinstance(node, ast.Assign) and any(
                    getattr(t, "id", None) == "SYSTEM_PROMPT_PUBLIC" for t in node.targets):
                # The agent answers in the user's language (LANGUAGE_RULE), so drop the
                # backend's "answer in Vietnamese" line from our copy. chat.py is unchanged.
                return ast.literal_eval(node.value).replace("- Trả lời bằng tiếng Việt\n", "")
    except (OSError, SyntaxError, ValueError):
        pass
    return "You are the clinic's AI assistant."


def knowledge() -> str:
    """Every .md / .txt file in knowledge/, pasted into the prompt as is."""
    files = sorted(KNOWLEDGE_DIR.glob("*.md")) + sorted(KNOWLEDGE_DIR.glob("*.txt"))
    parts = [f"### {f.name}\n{text}" for f in files
             if (text := f.read_text(encoding="utf-8").strip())]
    if not parts:
        return ""
    kb = "\n\n".join(parts)
    if len(kb) > KNOWLEDGE_LIMIT:
        print(f"[warning] knowledge/ has {len(kb)} characters; the agent only reads the first "
              f"{KNOWLEDGE_LIMIT}. Please shorten the files.", file=sys.stderr)
        kb = kb[:KNOWLEDGE_LIMIT]
    return ("\n\nClinic knowledge base. Answer questions about procedures and rules from it. "
            "If the answer is not here, say you do not have that information and suggest "
            "contacting the clinic. Do not make anything up.\n" + kb + "\n")


def system_prompt() -> str:
    # A small model gets date arithmetic wrong ("this Thursday"), so list the next 14 days.
    today = date.today()
    monday = today - timedelta(days=today.weekday())
    weeks = {0: "this week (tuần này)", 1: "next week (tuần sau)", 2: "in 2 weeks (2 tuần nữa)"}
    labels = {0: ", today (hôm nay)", 1: ", tomorrow (ngày mai)",
              2: ", day after tomorrow (ngày kia)"}
    rows = []
    for i in range(14):
        d = today + timedelta(days=i)
        en, vi = WEEKDAYS[d.weekday()]
        week = weeks[(d - monday).days // 7]
        rows.append(f"- {en} ({vi}), {week} = {d.isoformat()}{labels.get(i, '')}")
    return (clinic_prompt() + knowledge() + AGENT_RULES +
            "- When the user names a day such as 'Thursday this week' or 'next Monday', look it up"
            " in the table below and call the tool right away. Do not ask for the date again.\n"
            "\nDate table (weeks start on Monday):\n" + "\n".join(rows) + LANGUAGE_RULE)


def confirm(name: str, args: dict) -> bool:
    print(f"\n[agent wants to run] {name} {json.dumps(args, ensure_ascii=False)}")
    return input("Confirm? (y/N): ").strip().lower() in {"y", "yes", "co", "có"}


class Agent:
    def __init__(self, llm_url: str, model: str, clinic_url: str, verbose: bool = True,
                 max_steps: int = 6):
        self.llm = OpenAI(base_url=llm_url, api_key="local")  # the local server ignores the key
        self.model = model
        self.api = ClinicAPI(clinic_url)
        self.verbose = verbose
        self.max_steps = max_steps
        self.messages = [{"role": "system", "content": system_prompt()}]

    def ask(self, text: str) -> str:
        self.messages.append({"role": "user", "content": text})
        for _ in range(self.max_steps):
            resp = self.llm.chat.completions.create(
                model=self.model, messages=self.messages, tools=TOOLS,
                temperature=0.2, max_tokens=700)
            msg = resp.choices[0].message
            if not msg.tool_calls:
                answer = (msg.content or "").strip()
                self.messages.append({"role": "assistant", "content": answer})
                return answer

            self.messages.append({
                "role": "assistant", "content": msg.content or "",
                "tool_calls": [{"id": c.id, "type": "function",
                                "function": {"name": c.function.name,
                                             "arguments": c.function.arguments}}
                               for c in msg.tool_calls]})
            for call in msg.tool_calls:
                name = call.function.name
                try:
                    args = json.loads(call.function.arguments or "{}")
                except json.JSONDecodeError:
                    args = {}
                if name in WRITE_TOOLS and not confirm(name, args):
                    result = {"error": "The user did not confirm. Nothing was done."}
                else:
                    result = self.api.call(name, args)
                if self.verbose:
                    preview = json.dumps(result, ensure_ascii=False)
                    print(f"  · tool {name}({json.dumps(args, ensure_ascii=False)}) -> "
                          f"{preview[:160]}{'…' if len(preview) > 160 else ''}")
                self.messages.append({"role": "tool", "tool_call_id": call.id,
                                      "content": json.dumps(result, ensure_ascii=False)})
        return "(The agent stopped: too many tool steps.)"


def main() -> None:
    p = argparse.ArgumentParser(description="Local clinic agent (Qwen on this machine)")
    p.add_argument("-q", "--question", help="ask one question, then exit")
    p.add_argument("--llm-url", default=os.environ.get("LLM_URL", "http://127.0.0.1:8080/v1"))
    p.add_argument("--model", default=os.environ.get("LLM_MODEL", "mlx-community/Qwen3.5-4B-4bit"))
    p.add_argument("--clinic-url", default=os.environ.get("CLINIC_URL", "http://127.0.0.1:8000"))
    p.add_argument("--quiet", action="store_true", help="hide the tool-call lines")
    a = p.parse_args()

    agent = Agent(a.llm_url, a.model, a.clinic_url, verbose=not a.quiet)
    if a.question:
        print(agent.ask(a.question))
        return
    print("Clinic agent (local). Type 'exit' to quit.")
    while True:
        try:
            text = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if text.lower() in {"exit", "quit", "thoát"}:
            break
        if text:
            print("Agent:", agent.ask(text))


if __name__ == "__main__":
    main()

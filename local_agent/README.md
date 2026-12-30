# Local clinic agent (Qwen on your machine)

A small agent for the Clinic Management System. The model runs on your own machine: no Gemini, no API key.
The agent reads live backend data (doctors, free slots, appointments) through the API and can book appointments.

## Run it: one command

You need to be on the `final_project` branch, because the agent uses the `backend/` folder.

| Machine | Command |
|---|---|
| macOS, Linux | `cd local_agent && ./start.sh` |
| Windows | open the `local_agent` folder and double-click `start.bat` (or type `start.bat` in cmd) |

The command does all of the steps below. A step that is already done is skipped next time.

1. If [uv](https://docs.astral.sh/uv/) is missing, it asks to install it. uv installs Python 3.12 itself, so you do not need Python.
2. Installs packages into `local_agent/.venv` (agent) and `local_agent/.venv-backend` (backend). 1-3 minutes the first time.
3. Starts the clinic backend on SQLite. No Docker, Postgres or Redis needed.
   - The database is the file `local_agent/clinic_test.db`, with the test accounts from the main README.
   - If a backend already runs at `http://127.0.0.1:8000` (for example the Docker one), it uses that one.
4. Downloads the model (about 3 GB, first time only), checks its sha256, and starts the model server.
5. Opens the chat. Type `exit` or press Ctrl+C to quit. The servers started by this command stop too.

The first run takes about 5-10 minutes, mostly the model download. Later runs take about 10 seconds.

When the agent needs to log in (to see or book appointments), it asks for an email and password,
for example the test patient `alice.wilson@email.com`. To skip the prompt, set `CLINIC_EMAIL` and `CLINIC_PASSWORD`.

### Options

```bash
./start.sh -q "Any free slots this Thursday afternoon?"   # ask one question, then exit
./start.sh --serve-only                         # only start the model + backend (for the frontend or other code)
./start.sh --clinic-url http://127.0.0.1:8000   # use a backend that is already running
./start.sh --reset-db                           # delete and recreate the sample database
LLAMA_BUILD=vulkan ./start.sh                   # Windows/Linux with a GPU: run the model on the GPU via Vulkan
```
On Windows, use `start.bat` instead of `./start.sh`.

### Supported machines

| Machine | How the model runs | Tested |
|---|---|---|
| Apple Silicon Mac | MLX, `mlx-community/Qwen3.5-4B-4bit` | yes |
| Windows x64/ARM64, Linux x64/ARM64 | llama.cpp `b13810` (prebuilt binaries), `Qwen3.5-4B-Q4_K_M.gguf` | llama.cpp tested on a Mac; not yet on Windows/Linux |
| Intel Mac | not supported | - |

- **Requirements:** 8 GB RAM or more, about 5 GB free disk, Internet on the first run.
- **Speed:** on an M5 Mac, an answer takes about 4-6 seconds. CPU-only machines are slower.
- **Where the model is stored:** `~/.cache/huggingface` (MLX) or `~/.cache/clinic-local-agent` (llama.cpp). Deleting `local_agent` does not delete the model.
- **Logs:** in `local_agent/logs/`.

## What the agent can do

| Tool | Backend API | Login needed |
|---|---|---|
| `list_doctors(specialty?)` | `GET /doctors/` | no |
| `list_hospitals()` | `GET /hospitals/` | no |
| `find_free_slots(start_date, end_date?)` | `GET /appointments/available-range` | no |
| `my_appointments()` | `GET /appointments/me` | yes |
| `book_appointment(doctor_id, day, time, ...)` | `POST /appointments/book` | yes |

`book_appointment` changes data, so the program always asks `Confirm? (y/N)` in the terminal before calling the API.
This check is in the code, not in the prompt, so even a tricked model cannot book on its own.

The agent answers in the language the user writes in (Vietnamese or English).

## Knowledge base

Put clinic knowledge in `local_agent/knowledge/` as `.md` or `.txt` files: procedures, rules, FAQs.
Every file in the folder is pasted into the agent's prompt when it starts, so after adding or editing a file, restart the agent.

- Keep the whole folder under about 6,000 characters. The model is small and llama.cpp runs with an 8k-token context.
  Past that limit the agent prints a warning and reads only the start.
- Write facts only. When a question is not covered, the agent says it does not know and suggests contacting the clinic.
- `appointments.md` is a starting example: time slots, appointment statuses, canceling, password reset.
  It was written from the backend code and the design document.

Basic clinic info (hours, address, services) is not copied here: the agent reads `SYSTEM_PROMPT_PUBLIC`
in `backend/app/routers/chat.py`, the same prompt the Gemini chatbot uses.

## Files

| File | Purpose |
|---|---|
| `start.sh`, `start.bat` | install uv if missing, then run `run.py` |
| `run.py` | setup, start the backend + model server, open the chat. Uses only the Python standard library |
| `agent.py` | the loop: ask the model, run tools, answer |
| `clinic_tools.py` | the tools that call the backend API |
| `knowledge/` | the knowledge base files |

## Connect it to the backend chatbot (to replace Gemini)

Run `./start.sh --serve-only` to get the model API at `http://127.0.0.1:8080/v1`. It is OpenAI-compatible.
Then replace the body of `_chat_with_history` in `backend/app/routers/chat.py` as below and add `openai` to the requirements.
The name `"default_model"` means "the model that is running" and works for both MLX and llama.cpp.

```python
from openai import AsyncOpenAI
local_llm = AsyncOpenAI(base_url="http://127.0.0.1:8080/v1", api_key="local")

async def _chat_with_history(system_prompt, user_message, history=None) -> str:
    messages = [{"role": "system", "content": system_prompt}]
    for h in history or []:   # history is in Gemini format: {"role": "user"|"model", "parts": [text]}
        messages.append({"role": "assistant" if h["role"] == "model" else "user",
                         "content": h["parts"][0]})
    messages.append({"role": "user", "content": user_message})
    r = await local_llm.chat.completions.create(model="default_model", messages=messages, temperature=0.3)
    return r.choices[0].message.content
```

Note: `http://127.0.0.1:8080/v1` is the API base address, not a web page. Opening it in a browser shows "Not Found".
To check that the model is up, open `http://127.0.0.1:8080/v1/models`.

## Known limits (seen in testing)

- The 4B model is weak at date arithmetic, so the system prompt includes a table of the next 14 days with "this week" and "next week".
- Sometimes the model asks "do you agree?" in the chat before the terminal asks y/N, so the user confirms twice.
- Specialties in the database are in English (`Cardiology`, ...). The tool maps some common Vietnamese names to English.
- The hours in `SYSTEM_PROMPT_PUBLIC` (9:00-12:00, 14:00-17:00) differ from the backend's booking slots (08:30-16:30).

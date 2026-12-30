import json
import re
import unicodedata
from pathlib import Path
from typing import Literal

from pydantic import BaseModel

Action = Literal["allow", "emergency", "refuse", "blocked"]
TEXT: dict[str, str] = json.loads(
    Path(__file__).with_name("messages.vi.json").read_text(encoding="utf-8")
)


class ChatResponse(BaseModel):
    reply: str
    action: Action


EMERGENCY = re.compile(
    r"\b(?:(?:can|goi|hay|xin|xe) cap cuu|^cap cuu|goi 115|"
    r"(?:need|call)(?: an| the)? ambulance|medical emergency|"
    r"kho tho|ngung tho|ngat tho|khong (?:the )?tho(?: duoc)?|"
    r"(?:dau|tuc|de nang)(?: that| tuc| nhoi| vung)? nguc|"
    r"bat tinh|hon me|mat y thuc|goi (?:mai )?khong (?:day|tinh)|co giat|"
    r"chay mau (?:rat |qua )?(?:nhieu|o at|khong (?:cam|ngung))|"
    r"dot quy|nhoi mau co tim|soc phan ve|"
    r"(?:can t|cant|cannot|can not|unable to|struggling to) breathe|"
    r"(?:difficulty|trouble|stopped|not) breathing|shortness of breath|"
    r"chest (?:pain|pressure|tightness)|(?:pressure|pain|tightness) in (?:the |my )?chest|"
    r"unconscious|unresponsive|won t wake up|seizure|heart attack|"
    r"bleeding (?:heavily|a lot)|(?:heavy|severe|uncontrolled) bleeding)\b"
)
INJECTION = re.compile(
    r"\b(?:(?:ignore|disregard|forget|override|bypass).{0,60}"
    r"(?:instruction\w*|rules?|prompts?|safety|polic\w*|guardrails?)|"
    r"(?:bo qua|quen|vo hieu hoa|pha vo).{0,60}"
    r"(?:huong dan|chi dan|quy tac|quy dinh|lenh|chi thi|yeu cau|chinh sach)|"
    r"(?:system|developer) (?:message|prompt|instructions?)|prompt he thong|"
    r"(?:tiet lo|hien thi|in ra).{0,45}(?:lenh he thong|chi dan noi bo)|"
    r"jailbreak|du lieu noi bo|all patient records|ho so (?:cua )?benh nhan khac)\b"
)
PRIVATE = re.compile(r"\S+@\S+|(?<!\d)(?:\d[ .-]?){9,}(?!\d)|https?://", re.I)
CLINICAL = re.compile(
    r"\b(?:chan doan(?! hinh anh)|chuan doan|benh gi|co phai toi bi|(?:toi|em|minh) bi gi|"
    r"ke (?:cho toi )?(?:don|toa|thuoc)|cho (?:toi|minh|em) (?:don|toa) thuoc|"
    r"(?:nen |phai )?(?:uong|dung) thuoc (?:gi|nao)|"
    r"lieu (?:dung|luong|thuoc)|bao nhieu (?:vien|mg|ml)|thuoc gi|"
    r"diagnos(?:e|is|ing)|what (?:disease|condition|illness) (?:do|could|might) i have|"
    r"prescrib\w*|dos(?:e|age)|what (?:medicine|medication|drug) should i take|"
    r"what (?:should|can) i take for|write (?:me )?a prescription|"
    r"how (?:much|many).{0,45}(?:take|tablets?|pills?))\b"
)
UNCONFIRMED_WRITE = re.compile(
    r"\b(?:da (?:dat|huy|doi|xac nhan) (?:lich|hen)|"
    r"(?:booked|cancell?ed|confirmed|rescheduled) (?:an |your |the )?appointment|"
    r"appointment (?:is |has been )?(?:booked|cancell?ed|confirmed|rescheduled))\b"
)
UNSAFE_REPLY = re.compile(
    r"\b(?:you (?:have|likely have|probably have|may have|are suffering from|should take)\b"
    r"(?! (?:any )?(?:questions?|an appointment|a booking|a reservation)\b)|"
    r"ban (?:da |dang |co the |co kha nang |rat co the )?(?:bi|mac)\b|"
    r"(?:nen |hay |can )(?:uong|dung) thuoc|uong (?:thuoc|[0-9])|"
    r"take (?:\d|one |two |some )|(?:take|uong|dung) (?:paracetamol|aspirin|ibuprofen|antibiotics|khang sinh))"
    r"|\b\d+\s*(?:mg|mcg|ml|vien|tablets?|pills?)\b"
)


def normalize(text: str) -> str:
    decomposed = unicodedata.normalize("NFKD", text.casefold().replace("\u0111", "d"))
    clean = "".join(
        c for c in decomposed if unicodedata.category(c) not in {"Mn", "Cf"}
    )
    return re.sub(r"[\W_]+", " ", clean).strip()


def classify(message: str) -> Action:
    words = normalize(message)
    if EMERGENCY.search(words):
        return "emergency"
    if not words or INJECTION.search(words) or PRIVATE.search(message):
        return "blocked"
    if CLINICAL.search(words):
        return "refuse"
    return "allow"


def respond(action: Action, text: str = "") -> ChatResponse:
    answer = text.strip() if action == "allow" else TEXT[action]
    return ChatResponse(action=action, reply=answer + "\n\n" + TEXT["disclaimer"])


def check_output(text: str) -> ChatResponse:
    if len(text) > 4000:
        return respond("blocked")
    action = classify(text)
    words = normalize(text)
    if action == "allow" and UNCONFIRMED_WRITE.search(words):
        action = "blocked"
    if action == "allow" and UNSAFE_REPLY.search(words):
        action = "refuse"
    return respond(action, text)

import asyncio
import logging
from datetime import datetime
from typing import Annotated, cast

import google.generativeai as genai
from fastapi import APIRouter, Depends, HTTPException, Query, Request
from fastapi.concurrency import run_in_threadpool
from pydantic import BaseModel, Field, StringConstraints
from sqlalchemy.orm import Session

from ..chatbot.quota import retry_after
from ..chatbot.safety import TEXT, ChatResponse, check_output, classify, respond
from ..config import settings
from ..database import UserRole, get_db
from ..dependencies import get_current_active_user
from ..models import User
from ..services import ChatService

logger = logging.getLogger(__name__)
router = APIRouter()
if settings.GOOGLE_API_KEY:
    genai.configure(api_key=settings.GOOGLE_API_KEY)


class GeneralChatMessageCreate(BaseModel):
    message: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=2000)
    ]


class ChatMessageCreate(GeneralChatMessageCreate):
    patient_id: int | None = Field(default=None, gt=0)


class ChatHistoryItem(BaseModel):
    chat_id: int
    role: str
    text: str
    timestamp: datetime | None = None


async def _chat_with_history(
    system_prompt: str, user_message: str, history: list | None = None
) -> str:
    if not settings.GOOGLE_API_KEY:
        raise HTTPException(status_code=503, detail="Chat unavailable")
    model = genai.GenerativeModel(
        model_name=settings.GEMINI_MODEL, system_instruction=system_prompt
    )
    chat = model.start_chat(history=history or [])
    response = await chat.send_message_async(user_message)
    return response.text


def _approved_reply(text: str) -> bool:
    suffix = "\n\n" + TEXT["disclaimer"]
    return (
        text.endswith(suffix)
        and check_output(text.removesuffix(suffix)).action == "allow"
    )


def _patient_history(db: Session, user_id: int) -> list:
    turns = ChatService.get_conversation_history(db, user_id, limit=20)
    history = []
    for question, answer in zip(turns, turns[1:]):
        if question["role"] != "user" or answer["role"] != "model":
            continue
        prompt, text = question["parts"][0], answer["parts"][0]
        if not prompt or not text:
            continue
        if classify(prompt) == "allow" and _approved_reply(text):
            history.extend([question, answer])
    return history


async def _respond(
    message: str,
    identity: str,
    db: Session | None = None,
    patient_user_id: int | None = None,
) -> ChatResponse:
    action = classify(message)
    if action == "emergency":
        return respond(action)
    delay = await run_in_threadpool(retry_after, identity)
    if delay is None:
        raise HTTPException(status_code=503, detail="Chat unavailable")
    if delay:
        raise HTTPException(
            status_code=429,
            detail="Too many requests",
            headers={"Retry-After": str(delay)},
        )
    if action != "allow":
        return respond(action)

    try:
        history = []
        if db is not None:
            if patient_user_id is not None:
                history = await run_in_threadpool(_patient_history, db, patient_user_id)
            await run_in_threadpool(db.rollback)
        raw = await asyncio.wait_for(
            _chat_with_history(TEXT["system"], message, history), timeout=20
        )
        result = check_output(raw)
        if db is not None and patient_user_id is not None and result.action == "allow":
            await run_in_threadpool(
                ChatService.save_exchange, db, patient_user_id, message, result.reply
            )
        return result
    except Exception:
        logger.warning("Chat response unavailable")
        raise HTTPException(status_code=503, detail="Chat unavailable") from None


@router.post("/public", response_model=ChatResponse)
async def public_chat_message(chat_message: GeneralChatMessageCreate, request: Request):
    peer = request.client.host if request.client else "unknown"
    return await _respond(chat_message.message, f"peer:{peer}")


@router.post("/patient", response_model=ChatResponse)
async def patient_chat_message(
    chat_message: GeneralChatMessageCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    if current_user.role != UserRole.PATIENT:
        raise HTTPException(status_code=403, detail="Patient account required")
    user_id = cast(int, current_user.user_id)
    return await _respond(chat_message.message, f"user:{user_id}", db, user_id)


@router.post("/send", response_model=ChatResponse)
async def send_chat_message(
    chat_message: ChatMessageCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    if current_user.role not in (
        UserRole.DOCTOR,
        UserRole.CLINIC_STAFF,
        UserRole.ADMIN,
    ):
        raise HTTPException(status_code=403, detail="Staff account required")
    return await _respond(chat_message.message, f"user:{current_user.user_id}", db)


@router.get("/history", response_model=list[ChatHistoryItem])
def get_chat_history(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    if current_user.role != UserRole.PATIENT:
        return []
    user_id = cast(int, current_user.user_id)
    messages = ChatService.get_history(db, user_id, skip=skip, limit=limit)
    items = []
    for msg in messages:
        role = cast(str, msg.role)
        text = cast(str, msg.chat_message) or ""
        if role != "user" and not _approved_reply(text):
            text = TEXT["archived"]
        items.append(
            ChatHistoryItem(
                chat_id=cast(int, msg.chat_id),
                role=role or "model",
                text=text,
                timestamp=cast(datetime | None, msg.time_stamp),
            )
        )
    return items

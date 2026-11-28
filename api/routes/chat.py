
from threading import Lock

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field

from app.chat_model import AgroDoctorChat
from helper.logs import logger



router = APIRouter(
    prefix="/api/chat",
    tags=["Agricultural AI Assistant"]
)

# Initialize the memory-intensive chat service only once.
_chat_lock = Lock()


def get_chat_service(request: Request) -> AgroDoctorChat:

    if request.app.state.chat_service is None:

        with _chat_lock:

            if request.app.state.chat_service is None:

                logger.info("Initializing AgroDoctor chat service...")

                request.app.state.chat_service = AgroDoctorChat()

                logger.info("AgroDoctor chat service initialized")

    return request.app.state.chat_service


class ChatRequest(BaseModel):

    question: str = Field(
        min_length=1,
        max_length=2000
    )

    session_id: str = Field(
        min_length=1,
        max_length=255
    )


class ChatSource(BaseModel):

    filename: str
    chunk_index: int
    score: float


class ChatResponse(BaseModel):

    answer: str
    sources: list[ChatSource]


@router.post(
    "/ask",
    response_model=ChatResponse
)
def ask_agrodoctor(
    payload: ChatRequest,
    chat_service: AgroDoctorChat = Depends(get_chat_service)
):

    try:

        result = chat_service.chat(
            question=payload.question,
            session_id=payload.session_id
        )

        return result

    except ValueError as exc:

        raise HTTPException(
            status_code=400,
            detail=str(exc)
        )

    except Exception:

        logger.exception("AgroDoctor chat request failed")

        raise HTTPException(
            status_code=500,
            detail="Unable to process your agricultural question"
        )

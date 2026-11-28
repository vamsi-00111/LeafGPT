from sqlalchemy import select

from database.schema import ChatMessage
from database.crud_operations import SessionLocal


class ChatRepository:

    def get_recent_history(
        self,
        session_id: str,
        limit: int = 10
    ) -> list[tuple[str, str]]:

        with SessionLocal() as session:

            statement = (
                select(ChatMessage)
                .where(ChatMessage.session_id == session_id)
                .order_by(ChatMessage.id.desc())
                .limit(limit * 2)
            )

            messages = list(
                session.execute(statement).scalars().all()
            )

            messages.reverse()

            history = []
            pending_question = None

            for message in messages:

                if message.role == "user":
                    pending_question = message.content

                elif message.role == "assistant" and pending_question:
                    history.append(
                        (pending_question, message.content)
                    )
                    pending_question = None

            return history[-limit:]

    def save_message(
        self,
        session_id: str,
        role: str,
        content: str
    ) -> ChatMessage:

        if role not in ("user", "assistant"):
            raise ValueError("Invalid chat message role")

        if not session_id or not session_id.strip():
            raise ValueError("Session ID cannot be empty")

        if not content or not content.strip():
            raise ValueError("Message content cannot be empty")

        with SessionLocal() as session:

            try:
                message = ChatMessage(
                    session_id=session_id,
                    role=role,
                    content=content
                )

                session.add(message)
                session.commit()
                session.refresh(message)

                return message

            except Exception:
                session.rollback()
                raise
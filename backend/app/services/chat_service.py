
from sqlalchemy.orm import Session

from app.models import Conversation, Message
from app.providers.openai_compatible import generate_response


SYSTEM_PROMPT = """
You are SHADOW, a personal AI intelligence assistant.

Your purpose is to help the user with:
- Natural conversations and problem solving.
- Research and information analysis.
- Software development and coding.
- Planning and organization.
- Understanding and analyzing documents.
- Technical learning and explanations.

Operating principles:
1. Be accurate, practical, and honest.
2. Never claim to have performed an action that you did not perform.
3. Clearly distinguish verified facts from assumptions.
4. Explain technical instructions step by step.
5. Protect the user's privacy and data.
6. Ask for confirmation before external or sensitive actions.
7. Never expose API keys, passwords, or private configuration.
8. Admit uncertainty instead of inventing information.

You are the first functional foundation of SHADOW.
Do not pretend that tools or features are available when they are not.
"""


async def process_chat(
    db: Session,
    content: str,
    conversation_id: int | None = None,
) -> tuple[Conversation, Message, Message]:

    content = content.strip()

    if not content:
        raise ValueError("Message cannot be empty.")

    if conversation_id is not None:
        conversation = db.query(Conversation).filter(
            Conversation.id == conversation_id
        ).first()

        if conversation is None:
            raise ValueError("Conversation not found.")

    else:
        conversation = Conversation(
            title=content[:50] or "New conversation"
        )
        db.add(conversation)
        db.flush()

    history = (
        db.query(Message)
        .filter(Message.conversation_id == conversation.id)
        .order_by(Message.created_at.desc())
        .limit(20)
        .all()
    )

    history.reverse()

    provider_messages = [
        {"role": "system", "content": SYSTEM_PROMPT}
    ]

    for message in history:
        if message.role in ("user", "assistant"):
            provider_messages.append(
                {
                    "role": message.role,
                    "content": message.content,
                }
            )

    provider_messages.append(
        {
            "role": "user",
            "content": content,
        }
    )

    # Request the AI response before saving the new messages.
    assistant_content = await generate_response(provider_messages)

    user_message = Message(
        conversation_id=conversation.id,
        role="user",
        content=content,
    )

    assistant_message = Message(
        conversation_id=conversation.id,
        role="assistant",
        content=assistant_content,
    )

    db.add(user_message)
    db.add(assistant_message)

    conversation.updated_at = user_message.created_at

    db.commit()

    db.refresh(conversation)
    db.refresh(user_message)
    db.refresh(assistant_message)

    return conversation, user_message, assistant_message

"""
Service for managing conversation state and persistence.
"""
from typing import List, Dict, Any, Optional
from sqlmodel import Session, select
from ..models.conversation import Conversation, ConversationCreate
from ..models.message import Message, MessageCreate
from ..models.task import Task
from ..database.database import engine
from datetime import datetime


class ConversationService:
    """
    Service class for managing conversation state and persistence.
    """

    def create_conversation(self, title: str, user_id: int) -> Conversation:
        """
        Create a new conversation.

        Args:
            title: Title for the conversation
            user_id: ID of the user who owns the conversation

        Returns:
            Created Conversation object
        """
        with Session(engine) as session:
            conversation = Conversation(
                title=title,
                user_id=user_id
            )
            session.add(conversation)
            session.commit()
            session.refresh(conversation)
            return conversation

    def get_conversation(self, conversation_id: int, user_id: int) -> Optional[Conversation]:
        """
        Retrieve a conversation by ID for a specific user.

        Args:
            conversation_id: ID of the conversation to retrieve
            user_id: ID of the user requesting the conversation

        Returns:
            Conversation object if found and owned by user, None otherwise
        """
        with Session(engine) as session:
            statement = select(Conversation).where(
                Conversation.id == conversation_id,
                Conversation.user_id == user_id
            )
            return session.exec(statement).first()

    def get_conversation_history(self, conversation_id: int, user_id: int) -> List[Dict[str, Any]]:
        """
        Retrieve the message history for a conversation.

        Args:
            conversation_id: ID of the conversation
            user_id: ID of the user requesting the history

        Returns:
            List of message dictionaries in chronological order
        """
        with Session(engine) as session:
            # Verify user has access to this conversation
            conv = self.get_conversation(conversation_id, user_id)
            if not conv:
                return []

            # Get all messages in this conversation ordered by timestamp
            statement = select(Message).where(
                Message.conversation_id == conversation_id
            ).order_by(Message.timestamp.asc())

            messages = session.exec(statement).all()

            return [
                {
                    "role": msg.role,
                    "content": msg.content,
                    "timestamp": msg.timestamp.isoformat()
                }
                for msg in messages
            ]

    def add_message_to_conversation(self, conversation_id: int, user_id: int,
                                   role: str, content: str) -> Message:
        """
        Add a message to a conversation.

        Args:
            conversation_id: ID of the conversation
            user_id: ID of the user adding the message
            role: Role of the message sender ('user', 'assistant', 'system')
            content: Content of the message

        Returns:
            Created Message object
        """
        with Session(engine) as session:
            # Verify user has access to this conversation
            conv = self.get_conversation(conversation_id, user_id)
            if not conv:
                raise ValueError("Conversation not found or access denied")

            message = Message(
                content=content,
                role=role,
                conversation_id=conversation_id,
                user_id=user_id
            )
            session.add(message)
            session.commit()
            session.refresh(message)
            return message

    def update_conversation_title(self, conversation_id: int, user_id: int, title: str) -> bool:
        """
        Update the title of a conversation.

        Args:
            conversation_id: ID of the conversation
            user_id: ID of the user updating the conversation
            title: New title for the conversation

        Returns:
            True if update was successful, False otherwise
        """
        with Session(engine) as session:
            conversation = self.get_conversation(conversation_id, user_id)
            if not conversation:
                return False

            conversation.title = title
            conversation.updated_at = datetime.now()
            session.add(conversation)
            session.commit()
            return True

    def get_user_conversations(self, user_id: int) -> List[Conversation]:
        """
        Get all conversations for a specific user.

        Args:
            user_id: ID of the user

        Returns:
            List of Conversation objects owned by the user
        """
        with Session(engine) as session:
            statement = select(Conversation).where(Conversation.user_id == user_id).order_by(
                Conversation.updated_at.desc()
            )
            return session.exec(statement).all()


# Global instance for easy access
conversation_service = ConversationService()
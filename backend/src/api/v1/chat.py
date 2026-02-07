"""
API endpoints for chat functionality with persistent conversation state.
"""
from fastapi import APIRouter, HTTPException, Depends
from typing import Dict, Any, List, Optional
from pydantic import BaseModel
from ...services.agent_service import agent_service
from ...services.conversation_service import conversation_service
from ...models.conversation import ConversationCreate
from datetime import datetime


router = APIRouter(prefix="/chat", tags=["chat"])


class ChatRequest(BaseModel):
    """
    Request model for chat endpoint.
    """
    message: str
    conversation_id: Optional[int] = None
    user_id: int = 1  # Placeholder for authentication - in real app this comes from auth


class ChatResponse(BaseModel):
    """
    Response model for chat endpoint.
    """
    response: str
    conversation_id: int
    message_id: int = None


@router.post("/", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest) -> ChatResponse:
    """
    Main chat endpoint that processes user messages through the AI agent
    with persistent conversation state.

    Args:
        request: Chat request containing the user message

    Returns:
        Chat response with the AI's reply and conversation ID
    """
    try:
        # Get conversation history if conversation_id is provided
        conversation_history = []
        conversation_obj = None

        if request.conversation_id:
            # Get existing conversation
            conversation_obj = conversation_service.get_conversation(
                request.conversation_id, request.user_id
            )
            if not conversation_obj:
                raise HTTPException(status_code=404, detail="Conversation not found or access denied")

            # Get message history for context
            conversation_history = conversation_service.get_conversation_history(
                request.conversation_id, request.user_id
            )
        else:
            # Create a new conversation
            title = f"Conversation {datetime.now().strftime('%Y-%m-%d %H:%M')}"
            conversation_obj = conversation_service.create_conversation(title, request.user_id)

        # Add the user's message to the conversation
        user_message = conversation_service.add_message_to_conversation(
            conversation_obj.id, request.user_id, "user", request.message
        )

        # Process the message through the agent with conversation history for context
        response_text = agent_service.process_message(
            user_message=request.message,
            conversation_history=conversation_history
        )

        # Add the assistant's response to the conversation
        assistant_message = conversation_service.add_message_to_conversation(
            conversation_obj.id, request.user_id, "assistant", response_text
        )

        # Update the conversation's last accessed time
        conversation_obj.last_accessed_at = datetime.now()
        from sqlmodel import Session
        from ...database.database import engine
        with Session(engine) as session:
            session.add(conversation_obj)
            session.commit()

        return ChatResponse(
            response=response_text,
            conversation_id=conversation_obj.id,
            message_id=assistant_message.id
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing chat: {str(e)}")


@router.get("/{conversation_id}")
async def get_conversation(conversation_id: int, user_id: int = 1):
    """
    Get a specific conversation by ID.

    Args:
        conversation_id: ID of the conversation to retrieve
        user_id: ID of the user requesting the conversation (placeholder)

    Returns:
        Conversation object with message history
    """
    try:
        conversation = conversation_service.get_conversation(conversation_id, user_id)
        if not conversation:
            raise HTTPException(status_code=404, detail="Conversation not found or access denied")

        history = conversation_service.get_conversation_history(conversation_id, user_id)

        return {
            "conversation": conversation,
            "messages": history
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving conversation: {str(e)}")


@router.get("/user/{user_id}")
async def get_user_conversations(user_id: int = 1):
    """
    Get all conversations for a user.

    Args:
        user_id: ID of the user (placeholder)

    Returns:
        List of user's conversations
    """
    try:
        conversations = conversation_service.get_user_conversations(user_id)
        return {"conversations": conversations}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving conversations: {str(e)}")


@router.post("/reset")
async def reset_conversation():
    """
    Endpoint to reset conversation context if needed.
    """
    # This would clear any cached conversation state
    return {"message": "Conversation context reset"}
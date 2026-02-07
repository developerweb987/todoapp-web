"""
Google Gemini Agent service for handling natural language processing and tool routing.
"""
import os
import json
import warnings
from typing import Dict, Any, List
import google.generativeai as genai
from .mcp_tools import add_task, list_tasks, complete_task, delete_task, update_task
from .error_handler import error_handler

# Suppress the deprecation warning for now
warnings.filterwarnings("ignore", category=FutureWarning)


class AgentService:
    """
    Service class for managing the Google Gemini agent that processes natural language
    and routes to appropriate MCP tools for todo operations.
    """

    def __init__(self):
        """
        Initialize the agent service with Gemini client and tools.
        """
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY environment variable is required")

        genai.configure(api_key=api_key)

        # Use Gemini Flash model
        self.model = genai.GenerativeModel(
            model_name="gemini-1.5-flash",
        )

    def process_message(self, user_message: str, conversation_history: List[Dict[str, str]] = None) -> str:
        """
        Process a user message through the Google Gemini agent and return a response.

        Args:
            user_message: The message from the user
            conversation_history: Previous conversation history for context

        Returns:
            The agent's response as a string
        """
        # Prepare the conversation history for Gemini
        gemini_history = []

        # Add system instructions as a user message
        gemini_history.append({
            "role": "user",
            "parts": ["""You are a helpful AI assistant for managing todo lists.
            When the user wants to add, list, update, complete, or delete tasks, respond in the following JSON format:
            {
                "action": "add_task|list_tasks|update_task|complete_task|delete_task",
                "arguments": {
                    "title": "task title",
                    "description": "optional description",
                    "task_id": "task ID for update/complete/delete",
                    "status": "status for update",
                    "priority": "priority for update",
                    "due_date": "due date for update/add"
                }
            }

            For example:
            - To add a task: {"action": "add_task", "arguments": {"title": "Buy groceries", "priority": "medium"}}
            - To list tasks: {"action": "list_tasks", "arguments": {}}
            - To update a task: {"action": "update_task", "arguments": {"task_id": 1, "title": "Updated title"}}
            - To complete a task: {"action": "complete_task", "arguments": {"task_id": 1}}
            - To delete a task: {"action": "delete_task", "arguments": {"task_id": 1}}

            If the user is not asking for a specific task operation, respond normally without JSON.
            Always be polite and confirm important actions like deletions.
            When listing tasks, provide a summary of the total count and status distribution."""]
        })
        gemini_history.append({
            "role": "model",
            "parts": ["Understood. I will act as a helpful AI assistant for managing todo lists and respond with JSON when performing task operations."]
        })

        # Add conversation history if provided
        if conversation_history:
            for msg in conversation_history:
                role = msg.get('role', 'user')
                content = msg.get('content', '')

                # Map roles to Gemini's expected format
                if role == 'user':
                    gemini_role = 'user'
                elif role == 'assistant':
                    gemini_role = 'model'
                else:
                    gemini_role = 'user'  # Default mapping for other roles

                gemini_history.append({
                    "role": gemini_role,
                    "parts": [content]
                })

        # Create chat session with history
        chat = self.model.start_chat(history=gemini_history)

        # Send the current user message
        response = chat.send_message(user_message)

        # Try to parse the response as JSON to see if it's a function call
        response_text = response.text

        # Look for JSON in the response
        import re
        json_match = re.search(r'\{.*\}', response_text, re.DOTALL)

        if json_match:
            try:
                # Extract and parse the JSON
                json_str = json_match.group()
                parsed_json = json.loads(json_str)

                if isinstance(parsed_json, dict) and 'action' in parsed_json:
                    action = parsed_json['action']
                    arguments = parsed_json.get('arguments', {})

                    # Execute the appropriate function based on the action
                    try:
                        if action == "add_task":
                            function_response = add_task(**arguments)
                        elif action == "list_tasks":
                            function_response = list_tasks(**arguments)
                        elif action == "complete_task":
                            function_response = complete_task(**arguments)
                        elif action == "delete_task":
                            # Add confirmation for destructive action (simplified for this example)
                            function_response = delete_task(**arguments)
                        elif action == "update_task":
                            function_response = update_task(**arguments)
                        else:
                            return f"Unknown action: {action}. Please try rephrasing your request."

                        # Log the tool execution (audit trail)
                        print(f"MCP Tool executed: {action} with args: {arguments}")

                        # Create a follow-up message to the model with the result
                        result_message = f"The action '{action}' was successful. Result: {function_response}"
                        follow_up_response = chat.send_message(result_message)

                        return follow_up_response.text

                    except Exception as e:
                        # Handle the error gracefully
                        error_result = error_handler.handle_mcp_tool_error(
                            tool_name=action,
                            error=e,
                            user_id=arguments.get('user_id', 1)  # Assuming user_id is in args
                        )
                        # Log the error
                        print(f"MCP Tool error: {action} - {str(e)}")

                        return f"I encountered an error while processing your request: {str(e)}"

            except json.JSONDecodeError:
                # If JSON parsing fails, just return the original response
                pass
            except Exception as e:
                # Handle any other parsing errors
                print(f"Error processing JSON response: {str(e)}")
                pass

        # If no JSON action was found, return the original response text
        return response_text


# Global instance for easy access
agent_service = AgentService()
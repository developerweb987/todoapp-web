"""
Comprehensive error handling and validation service.
"""
from typing import Dict, Any
import logging
from datetime import datetime
import traceback


# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ErrorHandler:
    """
    Service class for comprehensive error handling and validation.
    """

    @staticmethod
    def log_error(error: Exception, context: str = "", user_id: int = None):
        """
        Log an error with context and user information.

        Args:
            error: The exception that occurred
            context: Additional context about where the error occurred
            user_id: ID of the user involved (if applicable)
        """
        logger.error(
            f"Error in {context}: {str(error)} | "
            f"User ID: {user_id} | "
            f"Timestamp: {datetime.now().isoformat()} | "
            f"Traceback: {traceback.format_exc()}"
        )

    @staticmethod
    def handle_mcp_tool_error(tool_name: str, error: Exception, user_id: int = None) -> Dict[str, Any]:
        """
        Handle errors specifically for MCP tool executions.

        Args:
            tool_name: Name of the MCP tool that failed
            error: The exception that occurred
            user_id: ID of the user who triggered the tool

        Returns:
            Dictionary with user-friendly error message
        """
        ErrorHandler.log_error(error, f"MCP Tool: {tool_name}", user_id)

        # Map specific errors to user-friendly messages
        error_msg = str(error)

        if "not found" in error_msg.lower():
            user_friendly_msg = f"The requested item was not found. Please check the details and try again."
        elif "invalid" in error_msg.lower() or "valueerror" in str(type(error)).lower():
            user_friendly_msg = f"Invalid input provided. Please check your input and try again."
        elif "permission" in error_msg.lower() or "access" in error_msg.lower():
            user_friendly_msg = f"You don't have permission to perform this action."
        else:
            user_friendly_msg = f"An error occurred while processing your request. Please try again."

        return {
            "error": True,
            "message": user_friendly_msg,
            "tool_name": tool_name,
            "timestamp": datetime.now().isoformat()
        }

    @staticmethod
    def validate_input(data: Dict[str, Any], required_fields: list = None,
                      field_validators: Dict[str, callable] = None) -> tuple[bool, str]:
        """
        Validate input data for required fields and custom validations.

        Args:
            data: Input data to validate
            required_fields: List of required field names
            field_validators: Dictionary mapping field names to validation functions

        Returns:
            Tuple of (is_valid, error_message)
        """
        if required_fields:
            for field in required_fields:
                if field not in data or data[field] is None:
                    return False, f"Required field '{field}' is missing"

        if field_validators:
            for field, validator in field_validators.items():
                if field in data and data[field] is not None:
                    try:
                        validator(data[field])
                    except (ValueError, TypeError) as e:
                        return False, f"Field '{field}' is invalid: {str(e)}"

        return True, ""

    @staticmethod
    def safe_execute_with_retry(func, max_retries: int = 3, delay: float = 1.0,
                               user_id: int = None, context: str = ""):
        """
        Execute a function with retry mechanism for transient failures.

        Args:
            func: Function to execute
            max_retries: Maximum number of retry attempts
            delay: Delay between retries in seconds
            user_id: ID of the user (for logging)
            context: Context for logging

        Returns:
            Result of the function execution
        """
        import time

        last_exception = None

        for attempt in range(max_retries + 1):
            try:
                return func()
            except Exception as e:
                last_exception = e
                ErrorHandler.log_error(
                    e,
                    f"{context} - Attempt {attempt + 1}/{max_retries + 1}",
                    user_id
                )

                if attempt < max_retries:
                    # Exponential backoff
                    time.sleep(delay * (2 ** attempt))
                else:
                    # All retries exhausted
                    logger.error(f"All {max_retries + 1} attempts failed for {context}")
                    raise last_exception


# Global instance
error_handler = ErrorHandler()
"""
Unit tests for MCP tools.
"""
import pytest
from unittest.mock import patch, MagicMock
from src.services.mcp_tools.add_task import add_task
from src.services.mcp_tools.list_tasks import list_tasks
from src.services.mcp_tools.complete_task import complete_task
from src.services.mcp_tools.delete_task import delete_task
from src.services.mcp_tools.update_task import update_task
from src.models.task import TaskStatus, TaskPriority


class TestMCPTasks:
    """Test suite for MCP tools."""

    @patch('src.services.mcp_tools.add_task.Session')
    @patch('src.services.mcp_tools.add_task.engine')
    def test_add_task_success(self, mock_engine, mock_session_class):
        """Test successful addition of a task."""
        mock_session = MagicMock()
        mock_session_class.return_value.__enter__.return_value = mock_session

        # Mock task object
        mock_task = MagicMock()
        mock_task.id = 1
        mock_task.title = "Test Task"
        mock_task.description = "Test Description"
        mock_task.status = TaskStatus.PENDING
        mock_task.priority = TaskPriority.MEDIUM
        mock_task.due_date = None
        mock_task.created_at = "2023-01-01T00:00:00"

        mock_session.add.return_value = None
        mock_session.commit.return_value = None
        mock_session.refresh.return_value = None
        mock_session.exec.return_value.first.return_value = mock_task

        result = add_task(
            title="Test Task",
            description="Test Description",
            priority="medium",
            user_id=1
        )

        assert result["title"] == "Test Task"
        assert result["description"] == "Test Description"
        mock_session.add.assert_called_once()

    @patch('src.services.mcp_tools.list_tasks.Session')
    @patch('src.services.mcp_tools.list_tasks.engine')
    def test_list_tasks_success(self, mock_engine, mock_session_class):
        """Test successful listing of tasks."""
        mock_session = MagicMock()
        mock_session_class.return_value.__enter__.return_value = mock_session

        # Mock task objects
        mock_task = MagicMock()
        mock_task.id = 1
        mock_task.title = "Test Task"
        mock_task.status = TaskStatus.PENDING
        mock_task.priority = TaskPriority.MEDIUM
        mock_task.due_date = None
        mock_task.created_at = "2023-01-01T00:00:00"
        mock_task.completed_at = None

        mock_session.exec.return_value.all.return_value = [mock_task]

        result = list_tasks()

        assert len(result["tasks"]) == 1
        assert result["tasks"][0]["title"] == "Test Task"

    @patch('src.services.mcp_tools.complete_task.Session')
    @patch('src.services.mcp_tools.complete_task.select')
    @patch('src.services.mcp_tools.complete_task.engine')
    def test_complete_task_success(self, mock_engine, mock_select, mock_session_class):
        """Test successful completion of a task."""
        mock_session = MagicMock()
        mock_session_class.return_value.__enter__.return_value = mock_session

        # Mock task object
        mock_task = MagicMock()
        mock_task.id = 1
        mock_task.title = "Test Task"
        mock_task.status = TaskStatus.PENDING
        mock_task.priority = TaskPriority.MEDIUM
        mock_task.due_date = None
        mock_task.completed_at = None

        mock_session.exec.return_value.first.return_value = mock_task

        result = complete_task(task_id=1)

        assert result["status"] == "completed"
        assert result["title"] == "Test Task"
        mock_session.add.assert_called_once()

    def test_add_task_invalid_priority(self):
        """Test adding a task with invalid priority."""
        with pytest.raises(ValueError) as exc_info:
            add_task(
                title="Test Task",
                priority="invalid_priority",
                user_id=1
            )

        assert "Invalid priority" in str(exc_info.value)

    def test_add_task_missing_title(self):
        """Test adding a task without title should fail."""
        with pytest.raises(Exception):
            add_task(title="", user_id=1)  # Empty title should cause validation to fail
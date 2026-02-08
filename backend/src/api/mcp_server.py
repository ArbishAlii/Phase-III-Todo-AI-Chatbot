"""Official MCP Server implementation with stateless tools for task management."""
import asyncio
import json
from typing import Dict, Any, List, Optional
from sqlmodel import Session, select
from datetime import datetime
import uuid

from ..database import engine
from ..models.task import Task
from ..models.chat import Conversation, Message


def add_task(user_id: str, title: str, description: Optional[str] = None) -> Dict[str, Any]:
    """
    MCP Tool: Add a new task for the user.

    Args:
        user_id: UUID string of the user
        title: Title of the task
        description: Optional description of the task

    Returns:
        Dictionary with task details and operation status
    """
    try:
        # Convert user_id string to UUID
        user_uuid = uuid.UUID(user_id)

        # Create new task instance
        task = Task(
            user_id=user_uuid,
            title=title,
            description=description,
            is_completed=False,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )

        # Save to database
        with Session(engine) as session:
            session.add(task)
            session.commit()
            session.refresh(task)

        return {
            "success": True,
            "message": f"Task '{task.title}' added successfully",
            "task": {
                "id": task.id,
                "title": task.title,
                "description": task.description,
                "is_completed": task.is_completed,
                "created_at": task.created_at.isoformat()
            }
        }
    except ValueError:
        return {
            "success": False,
            "error": "Invalid user_id format"
        }
    except Exception as e:
        return {
            "success": False,
            "error": f"Failed to add task: {str(e)}"
        }


def list_tasks(user_id: str, status: str = "all") -> Dict[str, Any]:
    """
    MCP Tool: List tasks for the user with optional status filtering.

    Args:
        user_id: UUID string of the user
        status: Filter status ('all', 'pending', 'completed')

    Returns:
        Dictionary with list of tasks and operation status
    """
    try:
        # Convert user_id string to UUID
        user_uuid = uuid.UUID(user_id)

        # Build query based on status filter
        query = select(Task).where(Task.user_id == user_uuid)

        if status == "pending":
            query = query.where(Task.is_completed == False)
        elif status == "completed":
            query = query.where(Task.is_completed == True)

        query = query.order_by(Task.created_at.desc())

        # Execute query
        with Session(engine) as session:
            tasks = session.exec(query).all()

        task_list = []
        for task in tasks:
            task_list.append({
                "id": task.id,
                "title": task.title,
                "description": task.description,
                "is_completed": task.is_completed,
                "created_at": task.created_at.isoformat()
            })

        return {
            "success": True,
            "message": f"Found {len(task_list)} tasks",
            "tasks": task_list
        }
    except ValueError:
        return {
            "success": False,
            "error": "Invalid user_id format"
        }
    except Exception as e:
        return {
            "success": False,
            "error": f"Failed to list tasks: {str(e)}"
        }


def complete_task(user_id: str, task_id: int) -> Dict[str, Any]:
    """
    MCP Tool: Mark a task as completed.

    Args:
        user_id: UUID string of the user
        task_id: ID of the task to complete

    Returns:
        Dictionary with task details and operation status
    """
    try:
        # Convert user_id string to UUID
        user_uuid = uuid.UUID(user_id)

        # Find the task and verify ownership
        with Session(engine) as session:
            statement = select(Task).where(Task.id == task_id, Task.user_id == user_uuid)
            task = session.exec(statement).first()

            if not task:
                return {
                    "success": False,
                    "error": f"Task with ID {task_id} not found or not owned by user"
                }

            # Update task status
            task.is_completed = True
            task.updated_at = datetime.utcnow()
            session.add(task)
            session.commit()
            session.refresh(task)

        return {
            "success": True,
            "message": f"Task '{task.title}' marked as completed",
            "task": {
                "id": task.id,
                "title": task.title,
                "description": task.description,
                "is_completed": task.is_completed,
                "updated_at": task.updated_at.isoformat()
            }
        }
    except ValueError:
        return {
            "success": False,
            "error": "Invalid user_id format"
        }
    except Exception as e:
        return {
            "success": False,
            "error": f"Failed to complete task: {str(e)}"
        }


def delete_task(user_id: str, task_id: int) -> Dict[str, Any]:
    """
    MCP Tool: Delete a task.

    Args:
        user_id: UUID string of the user
        task_id: ID of the task to delete

    Returns:
        Dictionary with operation status
    """
    try:
        # Convert user_id string to UUID
        user_uuid = uuid.UUID(user_id)

        # Find the task and verify ownership
        with Session(engine) as session:
            statement = select(Task).where(Task.id == task_id, Task.user_id == user_uuid)
            task = session.exec(statement).first()

            if not task:
                return {
                    "success": False,
                    "error": f"Task with ID {task_id} not found or not owned by user"
                }

            # Delete the task
            session.delete(task)
            session.commit()

        return {
            "success": True,
            "message": f"Task '{task.title}' deleted successfully"
        }
    except ValueError:
        return {
            "success": False,
            "error": "Invalid user_id format"
        }
    except Exception as e:
        return {
            "success": False,
            "error": f"Failed to delete task: {str(e)}"
        }


def update_task(user_id: str, task_id: int, title: Optional[str] = None, description: Optional[str] = None) -> Dict[str, Any]:
    """
    MCP Tool: Update a task's title or description.

    Args:
        user_id: UUID string of the user
        task_id: ID of the task to update
        title: New title (optional)
        description: New description (optional)

    Returns:
        Dictionary with updated task details and operation status
    """
    try:
        # Convert user_id string to UUID
        user_uuid = uuid.UUID(user_id)

        # Find the task and verify ownership
        with Session(engine) as session:
            statement = select(Task).where(Task.id == task_id, Task.user_id == user_uuid)
            task = session.exec(statement).first()

            if not task:
                return {
                    "success": False,
                    "error": f"Task with ID {task_id} not found or not owned by user"
                }

            # Update task fields if provided
            original_title = task.title
            if title is not None:
                task.title = title
            if description is not None:
                task.description = description

            task.updated_at = datetime.utcnow()
            session.add(task)
            session.commit()
            session.refresh(task)

        return {
            "success": True,
            "message": f"Task updated successfully from '{original_title}' to '{task.title}'",
            "task": {
                "id": task.id,
                "title": task.title,
                "description": task.description,
                "is_completed": task.is_completed,
                "updated_at": task.updated_at.isoformat()
            }
        }
    except ValueError:
        return {
            "success": False,
            "error": "Invalid user_id format"
        }
    except Exception as e:
        return {
            "success": False,
            "error": f"Failed to update task: {str(e)}"
        }


# Export the tools for MCP
MCP_TOOLS = {
    "add_task": add_task,
    "list_tasks": list_tasks,
    "complete_task": complete_task,
    "delete_task": delete_task,
    "update_task": update_task
}
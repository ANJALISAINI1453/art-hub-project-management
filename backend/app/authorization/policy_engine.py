from fastapi import HTTPException, status
from app.models.task import TaskStatus
from app.models.user import User


class Action:
    VIEW_PROJECT = "view_project"
    UPDATE_PROJECT = "update_project"
    DELETE_PROJECT = "delete_project"
    MANAGE_MEMBERS = "manage_members"
    CREATE_TASK = "create_task"
    UPDATE_TASK = "update_task"
    DELETE_TASK = "delete_task"
    COMPLETE_TASK = "complete_task"


def is_project_member(user: User, project):
    return (
        project.owner_id == user.id
        or any(member.user_id == user.id for member in project.members)
    )


def authorize(user: User, action: str, resource):
    allowed = False

    if action == Action.VIEW_PROJECT:
        allowed = is_project_member(user, resource)

    elif action in (
        Action.UPDATE_PROJECT,
        Action.DELETE_PROJECT,
        Action.MANAGE_MEMBERS
    ):
        allowed = resource.owner_id == user.id

    elif action == Action.CREATE_TASK:
        allowed = is_project_member(user, resource)

    elif action == Action.UPDATE_TASK:
        allowed = is_project_member(user, resource.project)

    elif action == Action.DELETE_TASK:
        allowed = (
            resource.status == TaskStatus.TODO
            and resource.project.owner_id == user.id
        )

    elif action == Action.COMPLETE_TASK:
        allowed = is_project_member(user, resource.project)

    if not allowed:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Policy denied: {action}"
        )

    return True
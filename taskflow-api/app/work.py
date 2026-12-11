from collections.abc import Sequence

from fastapi import APIRouter, Response

from app import contracts as body
from app import models
from app.database import DatabaseSession
from app.storage import TableAccess

router = APIRouter(prefix="/v1")


tasks = TableAccess(models.WorkItem, "Task")


@router.post("/tasks", response_model=body.TaskDetails, status_code=201, tags=["tasks"])
def add_task(payload: body.TaskInput, db: DatabaseSession) -> models.WorkItem:
    return tasks.add(db, payload.model_dump())


@router.get("/tasks", response_model=list[body.TaskDetails], tags=["tasks"])
def list_tasks(
    db: DatabaseSession,
    project_id: int | None = None,
    status: body.Progress | None = None,
    assignee_id: int | None = None,
    label_id: int | None = None,
    priority: body.Priority | None = None,
) -> Sequence[models.WorkItem]:
    return tasks.all(
        db,
        project_id=project_id,
        status=status,
        assignee_id=assignee_id,
        label_id=label_id,
        priority=priority,
    )


@router.get("/tasks/{task_id}", response_model=body.TaskDetails, tags=["tasks"])
def find_task(db: DatabaseSession, task_id: int) -> models.WorkItem:
    return tasks.find(db, task_id)


@router.patch("/tasks/{task_id}", response_model=body.TaskDetails, tags=["tasks"])
def edit_task(
    db: DatabaseSession, task_id: int, patch: body.TaskPatch
) -> models.WorkItem:
    return tasks.change(db, task_id, patch)


@router.delete("/tasks/{task_id}", status_code=204, tags=["tasks"])
def remove_task(db: DatabaseSession, task_id: int) -> Response:
    tasks.remove(db, task_id)
    return Response(status_code=204)


comments = TableAccess(models.Note, "Comment")


@router.post(
    "/comments", response_model=body.CommentDetails, status_code=201, tags=["comments"]
)
def add_comment(payload: body.CommentInput, db: DatabaseSession) -> models.Note:
    return comments.add(db, payload.model_dump())


@router.get("/comments", response_model=list[body.CommentDetails], tags=["comments"])
def list_comments(
    db: DatabaseSession, task_id: int | None = None, author_id: int | None = None
) -> Sequence[models.Note]:
    return comments.all(db, task_id=task_id, author_id=author_id)


@router.get(
    "/comments/{comment_id}", response_model=body.CommentDetails, tags=["comments"]
)
def find_comment(db: DatabaseSession, comment_id: int) -> models.Note:
    return comments.find(db, comment_id)


@router.patch(
    "/comments/{comment_id}", response_model=body.CommentDetails, tags=["comments"]
)
def edit_comment(
    db: DatabaseSession, comment_id: int, patch: body.CommentPatch
) -> models.Note:
    return comments.change(db, comment_id, patch)


@router.delete("/comments/{comment_id}", status_code=204, tags=["comments"])
def remove_comment(db: DatabaseSession, comment_id: int) -> Response:
    comments.remove(db, comment_id)
    return Response(status_code=204)

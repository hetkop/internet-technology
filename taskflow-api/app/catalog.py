from collections.abc import Sequence

from fastapi import APIRouter, Response

from app import contracts as body
from app import models
from app.database import DatabaseSession
from app.storage import TableAccess

router = APIRouter(prefix="/v1")


projects = TableAccess(models.Board, "Project")


@router.post(
    "/projects", response_model=body.ProjectDetails, status_code=201, tags=["projects"]
)
def add_project(payload: body.ProjectInput, db: DatabaseSession) -> models.Board:
    return projects.add(db, payload.model_dump())


@router.get("/projects", response_model=list[body.ProjectDetails], tags=["projects"])
def list_projects(db: DatabaseSession) -> Sequence[models.Board]:
    return projects.all(db)


@router.get(
    "/projects/{project_id}", response_model=body.ProjectDetails, tags=["projects"]
)
def find_project(db: DatabaseSession, project_id: int) -> models.Board:
    return projects.find(db, project_id)


@router.patch(
    "/projects/{project_id}", response_model=body.ProjectDetails, tags=["projects"]
)
def edit_project(
    db: DatabaseSession, project_id: int, patch: body.ProjectPatch
) -> models.Board:
    return projects.change(db, project_id, patch)


@router.delete("/projects/{project_id}", status_code=204, tags=["projects"])
def remove_project(db: DatabaseSession, project_id: int) -> Response:
    projects.remove(db, project_id)
    return Response(status_code=204)


labels = TableAccess(models.Tag, "Label")


@router.post(
    "/labels", response_model=body.LabelDetails, status_code=201, tags=["labels"]
)
def add_label(payload: body.LabelInput, db: DatabaseSession) -> models.Tag:
    return labels.add(db, payload.model_dump())


@router.get("/labels", response_model=list[body.LabelDetails], tags=["labels"])
def list_labels(db: DatabaseSession) -> Sequence[models.Tag]:
    return labels.all(db)


@router.get("/labels/{label_id}", response_model=body.LabelDetails, tags=["labels"])
def find_label(db: DatabaseSession, label_id: int) -> models.Tag:
    return labels.find(db, label_id)


@router.patch("/labels/{label_id}", response_model=body.LabelDetails, tags=["labels"])
def edit_label(
    db: DatabaseSession, label_id: int, patch: body.LabelPatch
) -> models.Tag:
    return labels.change(db, label_id, patch)


@router.delete("/labels/{label_id}", status_code=204, tags=["labels"])
def remove_label(db: DatabaseSession, label_id: int) -> Response:
    labels.remove(db, label_id)
    return Response(status_code=204)


users = TableAccess(models.Member, "User")


@router.post("/users", response_model=body.UserDetails, status_code=201, tags=["users"])
def add_user(payload: body.UserInput, db: DatabaseSession) -> models.Member:
    return users.add(db, payload.model_dump())


@router.get("/users", response_model=list[body.UserDetails], tags=["users"])
def list_users(db: DatabaseSession) -> Sequence[models.Member]:
    return users.all(db)


@router.get("/users/{user_id}", response_model=body.UserDetails, tags=["users"])
def find_user(db: DatabaseSession, user_id: int) -> models.Member:
    return users.find(db, user_id)


@router.patch("/users/{user_id}", response_model=body.UserDetails, tags=["users"])
def edit_user(
    db: DatabaseSession, user_id: int, patch: body.UserPatch
) -> models.Member:
    return users.change(db, user_id, patch)


@router.delete("/users/{user_id}", status_code=204, tags=["users"])
def remove_user(db: DatabaseSession, user_id: int) -> Response:
    users.remove(db, user_id)
    return Response(status_code=204)

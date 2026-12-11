"""HTTP request bodies and response models."""

from datetime import datetime
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, with_config
from typing_extensions import TypedDict

PositiveId = Annotated[int, Field(ge=1, le=2**31 - 1)]
Title = Annotated[str, Field(min_length=1, max_length=200)]
TagName = Annotated[str, Field(min_length=1, max_length=100)]
EmailAddress = Annotated[
    str, Field(max_length=254, pattern=r"^[^\s@]+@[^\s@]+\.[^\s@]+$")
]
HexColor = Annotated[str, Field(pattern=r"^#[0-9a-fA-F]{6}$")]
NoteText = Annotated[str, Field(min_length=1)]
Progress = Literal["open", "in_progress", "done"]
Priority = Literal["low", "medium", "high"]


class InputModel(BaseModel, extra="forbid"):
    pass


class OutputModel(BaseModel, from_attributes=True):
    id: int
    created_at: datetime


class ProjectInput(InputModel):
    name: Title
    description: str | None = None


@with_config(ConfigDict(extra="forbid"))
class ProjectPatch(TypedDict, total=False):
    name: Title
    description: str | None


class ProjectDetails(OutputModel):
    name: str
    description: str | None


class UserInput(InputModel):
    name: Title
    email: EmailAddress


@with_config(ConfigDict(extra="forbid"))
class UserPatch(TypedDict, total=False):
    name: Title
    email: EmailAddress


class UserDetails(OutputModel):
    name: str
    email: str


class LabelInput(InputModel):
    name: TagName
    color: HexColor | None = None


@with_config(ConfigDict(extra="forbid"))
class LabelPatch(TypedDict, total=False):
    name: TagName
    color: HexColor | None


class LabelDetails(OutputModel):
    name: str
    color: str | None


@with_config(ConfigDict(extra="forbid"))
class TaskPatch(TypedDict, total=False):
    title: Title
    description: str | None
    status: Progress
    priority: Priority
    project_id: PositiveId
    assignee_id: PositiveId | None
    label_id: PositiveId | None


class TaskInput(InputModel):
    title: Title
    project_id: PositiveId
    description: str | None = None
    status: Progress = "open"
    priority: Priority = "medium"
    assignee_id: PositiveId | None = None
    label_id: PositiveId | None = None


class TaskDetails(OutputModel):
    title: str
    description: str | None
    status: Progress
    priority: Priority
    project_id: int
    assignee_id: int | None
    label_id: int | None


class CommentInput(InputModel):
    task_id: PositiveId
    author_id: PositiveId
    body: NoteText


@with_config(ConfigDict(extra="forbid"))
class CommentPatch(TypedDict, total=False):
    task_id: PositiveId
    author_id: PositiveId
    body: NoteText


class CommentDetails(OutputModel):
    task_id: int
    author_id: int
    body: str

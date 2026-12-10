from datetime import datetime
from typing import Annotated, ClassVar, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator
from pydantic.json_schema import SkipJsonSchema

Name = Annotated[str, Field(min_length=1, max_length=200)]
Email = Annotated[str, Field(max_length=254, pattern=r"^[^\s@]+@[^\s@]+\.[^\s@]+$")]
LabelName = Annotated[str, Field(min_length=1, max_length=100)]
Color = Annotated[str, Field(pattern=r"^#[0-9A-Fa-f]{6}$")]
CommentBody = Annotated[str, Field(min_length=1)]
ResourceId = Annotated[int, Field(gt=0, le=2_147_483_647)]
TaskStatus = Literal["open", "in_progress", "done"]
TaskPriority = Literal["low", "medium", "high"]


class WritePayload(BaseModel):
    model_config = ConfigDict(extra="forbid")


def omitted() -> None:
    return None


class UpdatePayload(WritePayload):
    non_nullable_fields: ClassVar[tuple[str, ...]] = ()

    @model_validator(mode="after")
    def reject_nulls(self) -> Self:
        for field in self.non_nullable_fields:
            if field in self.model_fields_set and getattr(self, field) is None:
                raise ValueError(f"{field} cannot be null")
        return self


class Record(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime


class ProjectCreate(WritePayload):
    name: Name
    description: str | None = None


class ProjectUpdate(UpdatePayload):
    non_nullable_fields = ("name",)

    name: Name | SkipJsonSchema[None] = Field(default_factory=omitted)
    description: str | None = None


class ProjectRead(ProjectCreate, Record):
    pass


class UserCreate(WritePayload):
    name: Name
    email: Email


class UserUpdate(UpdatePayload):
    non_nullable_fields = ("name", "email")

    name: Name | SkipJsonSchema[None] = Field(default_factory=omitted)
    email: Email | SkipJsonSchema[None] = Field(default_factory=omitted)


class UserRead(UserCreate, Record):
    pass


class LabelCreate(WritePayload):
    name: LabelName
    color: Color | None = None


class LabelUpdate(UpdatePayload):
    non_nullable_fields = ("name",)

    name: LabelName | SkipJsonSchema[None] = Field(default_factory=omitted)
    color: Color | None = None


class LabelRead(LabelCreate, Record):
    pass


class TaskCreate(WritePayload):
    project_id: ResourceId
    title: Name
    description: str | None = None
    assignee_id: ResourceId | None = None
    label_id: ResourceId | None = None
    status: TaskStatus = "open"
    priority: TaskPriority = "medium"


class TaskUpdate(UpdatePayload):
    non_nullable_fields = ("project_id", "title", "status", "priority")

    project_id: ResourceId | SkipJsonSchema[None] = Field(default_factory=omitted)
    title: Name | SkipJsonSchema[None] = Field(default_factory=omitted)
    description: str | None = None
    assignee_id: ResourceId | None = None
    label_id: ResourceId | None = None
    status: TaskStatus | SkipJsonSchema[None] = Field(default_factory=omitted)
    priority: TaskPriority | SkipJsonSchema[None] = Field(default_factory=omitted)


class TaskRead(TaskCreate, Record):
    pass


class CommentCreate(WritePayload):
    task_id: ResourceId
    author_id: ResourceId
    body: CommentBody


class CommentUpdate(UpdatePayload):
    non_nullable_fields = ("task_id", "author_id", "body")

    task_id: ResourceId | SkipJsonSchema[None] = Field(default_factory=omitted)
    author_id: ResourceId | SkipJsonSchema[None] = Field(default_factory=omitted)
    body: CommentBody | SkipJsonSchema[None] = Field(default_factory=omitted)


class CommentRead(CommentCreate, Record):
    pass

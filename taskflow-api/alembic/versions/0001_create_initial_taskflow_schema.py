"""Baseline schema for the five persisted TaskFlow resources."""

import sqlalchemy as db
from alembic import op

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None

TABLE_ORDER = ("users", "projects", "labels", "tasks", "comments")


def identity_columns():
    return (
        db.Column("id", db.Integer, primary_key=True),
        db.Column(
            "created_at",
            db.DateTime(timezone=True),
            nullable=False,
            server_default=db.func.now(),
        ),
    )


def upgrade() -> None:
    op.create_table(
        "users",
        *identity_columns(),
        db.Column("email", db.String(254), nullable=False, unique=True),
        db.Column("name", db.String(200), nullable=False),
    )
    op.create_table(
        "projects",
        *identity_columns(),
        db.Column("description", db.Text),
        db.Column("name", db.String(200), nullable=False),
    )
    op.create_table(
        "labels",
        *identity_columns(),
        db.Column("color", db.String(7)),
        db.Column("name", db.String(100), nullable=False, unique=True),
    )
    op.create_table(
        "tasks",
        *identity_columns(),
        db.Column("title", db.String(200), nullable=False),
        db.Column("description", db.Text),
        db.Column("status", db.String(50), nullable=False, server_default="open"),
        db.Column("priority", db.String(10), nullable=False, server_default="medium"),
        db.Column(
            "project_id",
            db.Integer,
            db.ForeignKey("projects.id", ondelete="CASCADE"),
            nullable=False,
        ),
        db.Column(
            "assignee_id", db.Integer, db.ForeignKey("users.id", ondelete="SET NULL")
        ),
        db.Column(
            "label_id", db.Integer, db.ForeignKey("labels.id", ondelete="SET NULL")
        ),
        db.CheckConstraint(
            "status IN ('open', 'in_progress', 'done')", name="ck_tasks_status"
        ),
        db.CheckConstraint(
            "priority IN ('low', 'medium', 'high')", name="ck_tasks_priority"
        ),
    )
    op.create_table(
        "comments",
        *identity_columns(),
        db.Column(
            "author_id",
            db.Integer,
            db.ForeignKey("users.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        db.Column(
            "task_id",
            db.Integer,
            db.ForeignKey("tasks.id", ondelete="CASCADE"),
            nullable=False,
        ),
        db.Column("body", db.Text, nullable=False),
    )


def downgrade() -> None:
    for name in reversed(TABLE_ORDER):
        op.drop_table(name)

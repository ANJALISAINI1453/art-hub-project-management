
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(120), nullable=False),
        sa.Column("email", sa.String(255), nullable=False, unique=True),
        sa.Column("password_hash", sa.String(255), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True)),
        sa.Column("updated_at", sa.DateTime(timezone=True))
    )

    op.create_index("ix_users_email", "users", ["email"])

    op.create_table(
        "projects",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(160), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column(
            "owner_id",
            sa.Integer(),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False
        ),
        sa.Column("created_at", sa.DateTime(timezone=True)),
        sa.Column("updated_at", sa.DateTime(timezone=True))
    )

    op.create_index("ix_projects_owner_id", "projects", ["owner_id"])

    op.create_table(
        "project_members",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "project_id",
            sa.Integer(),
            sa.ForeignKey("projects.id", ondelete="CASCADE"),
            nullable=False
        ),
        sa.Column(
            "user_id",
            sa.Integer(),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False
        ),
        sa.Column("joined_at", sa.DateTime(timezone=True)),
        sa.UniqueConstraint(
            "project_id",
            "user_id",
            name="uq_project_member"
        )
    )

    op.create_index("ix_project_member_user", "project_members", ["user_id"])
    op.create_index("ix_project_member_project", "project_members", ["project_id"])

    task_status = postgresql.ENUM(
        "TODO",
        "IN_PROGRESS",
        "COMPLETED",
        name="taskstatus",
        create_type=False
    )

    task_priority = postgresql.ENUM(
        "LOW",
        "MEDIUM",
        "HIGH",
        name="taskpriority",
        create_type=False
    )

    # Create enum types only if they do not already exist.
    task_status.create(op.get_bind(), checkfirst=True)
    task_priority.create(op.get_bind(), checkfirst=True)

    op.create_table(
        "tasks",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "project_id",
            sa.Integer(),
            sa.ForeignKey("projects.id", ondelete="CASCADE"),
            nullable=False
        ),
        sa.Column("title", sa.String(200), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column(
            "created_by",
            sa.Integer(),
            sa.ForeignKey("users.id"),
            nullable=False
        ),
        sa.Column(
            "assignee_id",
            sa.Integer(),
            sa.ForeignKey("users.id"),
            nullable=True
        ),
        sa.Column("priority", task_priority, nullable=False),
        sa.Column("status", task_status, nullable=False),
        sa.Column("due_date", sa.DateTime(timezone=True)),
        sa.Column("created_at", sa.DateTime(timezone=True)),
        sa.Column("updated_at", sa.DateTime(timezone=True))
    )

    op.create_index("ix_task_project", "tasks", ["project_id"])
    op.create_index("ix_task_status", "tasks", ["status"])
    op.create_index("ix_task_priority", "tasks", ["priority"])
    op.create_index("ix_task_assignee", "tasks", ["assignee_id"])


def downgrade():
    op.drop_table("tasks")
    op.drop_table("project_members")
    op.drop_table("projects")
    op.drop_table("users")

    postgresql.ENUM(
        name="taskpriority",
        create_type=False
    ).drop(op.get_bind(), checkfirst=True)

    postgresql.ENUM(
        name="taskstatus",
        create_type=False
    ).drop(op.get_bind(), checkfirst=True)

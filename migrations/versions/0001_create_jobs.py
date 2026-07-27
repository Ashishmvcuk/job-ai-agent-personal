"""create jobs table"""

import sqlalchemy as sa
from alembic import op

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None
status = sa.Enum(
    "saved",
    "reviewing",
    "approved",
    "applied",
    "interview",
    "rejected",
    "offer",
    "withdrawn",
    name="applicationstatus",
)


def upgrade():
    op.create_table(
        "jobs",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("url", sa.String(1000), unique=True),
        sa.Column("title", sa.String(300), nullable=False),
        sa.Column("company", sa.String(300), nullable=False),
        sa.Column("normalized_title", sa.String(300), nullable=False),
        sa.Column("normalized_company", sa.String(300), nullable=False),
        sa.Column("location", sa.String(300), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("employment_type", sa.String(100), nullable=False),
        sa.Column("remote_status", sa.String(100), nullable=False),
        sa.Column("salary_or_rate", sa.String(200), nullable=False),
        sa.Column("score", sa.Float(), nullable=False),
        sa.Column("explanation", sa.Text(), nullable=False),
        sa.Column("application_content", sa.Text(), nullable=False),
        sa.Column("status", status, nullable=False),
        sa.Column("discovered_at", sa.DateTime(), nullable=False),
        sa.Column("applied_at", sa.DateTime()),
        sa.Column("notes", sa.Text(), nullable=False),
        sa.Column("recruiter_details", sa.Text(), nullable=False),
        sa.Column("follow_up_date", sa.Date()),
        sa.UniqueConstraint("normalized_company", "normalized_title", name="uq_job_identity"),
    )


def downgrade():
    op.drop_table("jobs")

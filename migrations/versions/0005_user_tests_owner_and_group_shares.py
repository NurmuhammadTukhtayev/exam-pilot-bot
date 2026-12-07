"""user tests: owner and group shares

Revision ID: 0005
Revises: 0004
Create Date: 2026-12-08
"""
from alembic import op
import sqlalchemy as sa


revision = '0005'
down_revision = '0004'
branch_labels = None
depends_on = None


def _drop_global_name_unique() -> None:
    """Drop the old 'theme names are unique across everyone' rule (0001 created it as name ... UNIQUE).

    Its name differs per database and history (PostgreSQL: themes_name_key; SQLite: unnamed, or named
    after a downgrade), so look it up instead of guessing.
    """
    bind = op.get_bind()
    found = [uc for uc in sa.inspect(bind).get_unique_constraints("themes") if uc["column_names"] == ["name"]]
    if not found:
        return
    name = found[0]["name"]
    if bind.dialect.name == "postgresql":
        op.drop_constraint(name, "themes", type_="unique")
        return
    # SQLite rebuilds the table; an unnamed constraint gets a name from this convention so it can be dropped.
    with op.batch_alter_table(
        "themes", naming_convention={"uq": "uq_%(table_name)s_%(column_0_name)s"}
    ) as batch_op:
        batch_op.drop_constraint(name or "uq_themes_name", type_="unique")


def upgrade() -> None:
    op.create_table(
        "theme_shares",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("theme_id", sa.Integer(), nullable=False),
        sa.Column("chat_id", sa.BigInteger(), nullable=False),
        sa.Column("shared_by", sa.BigInteger(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["chat_id"], ["group_chats.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["shared_by"], ["users.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["theme_id"], ["themes.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("theme_id", "chat_id", name="uq_theme_share"),
    )
    with op.batch_alter_table("theme_shares", schema=None) as batch_op:
        batch_op.create_index(batch_op.f("ix_theme_shares_chat_id"), ["chat_id"], unique=False)
        batch_op.create_index(batch_op.f("ix_theme_shares_theme_id"), ["theme_id"], unique=False)

    _drop_global_name_unique()
    with op.batch_alter_table("themes", schema=None) as batch_op:
        batch_op.add_column(sa.Column("owner_id", sa.BigInteger(), nullable=True))  # NULL = global test
        batch_op.create_index(batch_op.f("ix_themes_owner_id"), ["owner_id"], unique=False)
        batch_op.create_unique_constraint("uq_theme_owner_name", ["owner_id", "name"])
        batch_op.create_foreign_key("fk_themes_owner_id_users", "users", ["owner_id"], ["id"], ondelete="CASCADE")


def downgrade() -> None:
    with op.batch_alter_table("themes", schema=None) as batch_op:
        batch_op.drop_constraint("fk_themes_owner_id_users", type_="foreignkey")
        batch_op.drop_constraint("uq_theme_owner_name", type_="unique")
        batch_op.drop_index(batch_op.f("ix_themes_owner_id"))
        batch_op.drop_column("owner_id")
        batch_op.create_unique_constraint("themes_name_key", ["name"])  # fails if personal tests share names
    with op.batch_alter_table("theme_shares", schema=None) as batch_op:
        batch_op.drop_index(batch_op.f("ix_theme_shares_theme_id"))
        batch_op.drop_index(batch_op.f("ix_theme_shares_chat_id"))
    op.drop_table("theme_shares")

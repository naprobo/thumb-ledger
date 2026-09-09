"""
Alembic environment configuration.

The database connection is read from the DATABASE_URL environment variable.
"""
import os
import sys
from logging.config import fileConfig
from pathlib import Path

from alembic import context
from sqlalchemy import engine_from_config, pool

# Add backend/ to sys.path so the app package can be imported.
_backend_dir = Path(__file__).resolve().parent.parent
if str(_backend_dir) not in sys.path:
    sys.path.insert(0, str(_backend_dir))

# Import all models so Base.metadata contains every table.
from app.models import Base  # noqa: E402
from app.models import (  # noqa: E402, F401
    User,
    PasswordResetToken,
    Ledger,
    LedgerMember,
    ShareRequest,
    Subject,
    Transaction,
    TransactionItem,
    TransactionSubject,
    TransactionImage,
    RecurringTransaction,
    Budget,
    BudgetCategory,
    Preference,
    AuditLog,
)

# Alembic Config object.
config = context.config

# Configure logging from alembic.ini.
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Read DATABASE_URL from the environment.
# asyncpg does not support sync migrations, so use psycopg2 here.
database_url = os.environ.get("DATABASE_URL", "")

# Convert asyncpg URLs to psycopg2 URLs for Alembic sync mode.
if database_url.startswith("postgresql+asyncpg://"):
    database_url = database_url.replace("postgresql+asyncpg://", "postgresql+psycopg2://", 1)
elif database_url.startswith("postgresql://"):
    # Keep compatibility with plain PostgreSQL URLs.
    pass

if database_url:
    config.set_main_option("sqlalchemy.url", database_url)

# Use Base.metadata from imported models for autogenerate support.
target_metadata = Base.metadata


def run_migrations_offline() -> None:
    """Run migrations in offline mode without a database connection."""
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        # Enable enum comparison.
        compare_type=True,
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Run migrations in online mode with a database connection."""
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            # Enable enum comparison.
            compare_type=True,
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()

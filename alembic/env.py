from logging.config import fileConfig
import asyncio
import os
import sys

from alembic import context
from sqlalchemy import pool
# 1. Note the specific async engine builder imported here
from sqlalchemy.ext.asyncio import async_engine_from_config

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))

# Import your settings and database metadata
from app.config import settings  # Or wherever your config/settings object lives
from app.database import Base
from app.models.product import Product  # ensures model is registered

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode."""
    # Force the offline run to use the settings file URL if alembic.ini is empty
    url = settings.DATABASE_URL
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()


def do_run_migrations(connection) -> None:
    """Helper to run the actual migration operations synchronously inside the async context."""
    context.configure(connection=connection, target_metadata=target_metadata)
    with context.begin_transaction():
        context.run_migrations()


async def run_async_migrations() -> None:
    """Creates the async engine and manages the connection context."""
    # Extract config section dictionary safely
    section = config.get_section(config.config_ini_section, {})
    
    # Dynamically inject your settings URL so you don't have to hardcode it in alembic.ini
    section["sqlalchemy.url"] = settings.DATABASE_URL

    connectable = async_engine_from_config(
        section,
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    async with connectable.connect() as connection:
        # run_sync safely bridges the async connection into Alembic's sync engine
        await connection.run_sync(do_run_migrations)

    await connectable.dispose()


def run_migrations_online() -> None:
    """Run migrations in 'online' mode."""
    # Run our async block via the standard Python event loop
    asyncio.run(run_async_migrations())


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
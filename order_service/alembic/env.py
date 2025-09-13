import asyncio
from logging.config import fileConfig

from sqlalchemy import pool
from sqlalchemy.ext.asyncio import async_engine_from_config

from alembic import context

# Make sure all your models are imported here so that Base.metadata knows about them
from app.db.models import Base
from app.core.config import get_settings

# Alembic Config object, provides access to the values within the .ini file
config = context.config

# Interpret the config file for Python logging.
# This line reads the [loggers] section in your alembic.ini file.
# We add a check to ensure the config file name is present before using it.
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Get settings from your application's config management
settings = get_settings()

# The target_metadata for Alembic's autogenerate support
target_metadata = Base.metadata

# Override the sqlalchemy.url from the alembic.ini file with the one from your .env file
# This is the recommended practice to centralize configuration
if settings.database_url:
    config.set_main_option("sqlalchemy.url", settings.database_url)


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode.

    This configures the context with just a URL
    and not an Engine, though an Engine is acceptable
    here as well.  By skipping the Engine creation
    we don't even need a DBAPI to be available.

    Calls to context.execute() here emit the given string to the
    script output.

    """
    context.configure(
        url=config.get_main_option("sqlalchemy.url"),
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def do_run_migrations(connection) -> None:
    """
    Helper function to be passed to run_sync.
    Configures the context and runs the migrations.
    """
    context.configure(connection=connection, target_metadata=target_metadata)

    with context.begin_transaction():
        context.run_migrations()


async def run_migrations_online() -> None:
    """Run migrations in 'online' mode.

    In this scenario we need to create an Engine
    and associate a connection with the context.

    """
    # Get the alembic config section from the .ini file
    alembic_config_section = config.get_section(config.config_ini_section)

    # Raise an error if the section is missing, which prevents a crash.
    if alembic_config_section is None:
        raise ValueError(
            f"Alembic section '{config.config_ini_section}' not found in config file."
        )

    # Pass the validated config section to the engine creation function
    connectable = async_engine_from_config(
        alembic_config_section,
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)

    # Dispose of the engine to close all connections
    await connectable.dispose()


if context.is_offline_mode():
    run_migrations_offline()
else:
    asyncio.run(run_migrations_online())

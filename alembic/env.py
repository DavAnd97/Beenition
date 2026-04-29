import typing as t
from logging.config import fileConfig

import sqlalchemy as sa
from geoalchemy2 import alembic_helpers
from sqlalchemy import engine_from_config, pool

from alembic import context  # type: ignore
from src.adapter.repository.db_model.base import Base
from src.common import config as app_config

config = context.config  # type: ignore
url = app_config.config.DB_CONFIG.sqlalchemy_url.render_as_string(hide_password=False).replace(
    "%", "%%"
)
config.set_main_option("sqlalchemy.url", url)  # type: ignore

if config.config_file_name is not None:  # type: ignore
    fileConfig(config.config_file_name)  # type: ignore

target_metadata = Base.metadata


def run_migrations_offline() -> None:
    url = config.get_main_option("sqlalchemy.url")  # type: ignore
    context.configure(  # type: ignore
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        include_object=alembic_helpers.include_object,  # type: ignore
        process_revision_directives=alembic_helpers.writer,
        render_item=alembic_helpers.render_item,  # type: ignore
    )

    with context.begin_transaction():  # type: ignore
        context.run_migrations()  # type: ignore


def render_item(
    type_: str,
    obj: t.Any,
    autogen_context: t.Any,
) -> str | bool:
    spatial_type = alembic_helpers.render_item(type_, obj, autogen_context)  # type: ignore
    if spatial_type:
        return spatial_type

    if type_ == "type" and obj.__class__.__name__ == "PydanticType":
        return "postgresql.JSONB(astext_type=sa.Text())"
    return False


def run_migrations_online() -> None:
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),  # type: ignore
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(  # type: ignore
            connection=connection,
            target_metadata=target_metadata,
            render_item=render_item,
            include_object=alembic_helpers.include_object,  # type: ignore
            process_revision_directives=alembic_helpers.writer,
        )

        with context.begin_transaction():  # type: ignore
            result = connection.execute(
                sa.text(
                    """
                    SELECT EXISTS (
                        SELECT FROM information_schema.tables
                        WHERE  table_schema = 'public'
                        AND    table_name   = 'alembic_version'
                    );
                """
                )
            )
            table_exists = result.scalar()
            if table_exists:
                connection.execute(sa.text("LOCK TABLE alembic_version IN ACCESS EXCLUSIVE MODE"))
            context.run_migrations()  # type: ignore


if context.is_offline_mode():  # type: ignore
    run_migrations_offline()
else:
    run_migrations_online()

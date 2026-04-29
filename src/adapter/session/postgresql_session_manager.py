import typing as t

import sqlalchemy as sa
import sqlalchemy.orm as sa_orm

from src.usecase.protocol.repo.session import PSession


class PostgreSQLSessionManager(PSession):
    def __init__(
        self, *, db_url: sa.URL, echo: bool = False, pool_size: int = 10, max_overflow: int = 20
    ) -> None:
        self._engine: sa.Engine | None = None
        self._session: sa_orm.Session | None = None
        self._echo = echo
        self._pool_size = pool_size
        self._max_overflow = max_overflow
        self._db_url = db_url

    @property
    def engine(self) -> sa.Engine:
        if self._engine is None:
            self._engine = sa.create_engine(
                self._db_url,
                echo=self._echo,
                pool_size=self._pool_size,
                max_overflow=self._max_overflow,
            )
        return self._engine

    @property
    def session(self) -> sa_orm.Session:
        if self._session is None:
            self._session = sa_orm.Session(
                bind=self.engine, autocommit=False, autoflush=False, autobegin=False
            )
        return self._session

    @t.override
    def get_session(self) -> sa_orm.Session:
        return self.session

    @t.override
    def rollback_session(self) -> None:
        self.session.rollback()

    @t.override
    def commit_session(self) -> None:
        self.session.commit()

    @t.override
    def close_session(self) -> None:
        self.session.close()
        self._session = None

    @t.override
    def flush_session(self) -> None:
        self.session.flush()

    @t.override
    def check_connection(self) -> bool:
        try:
            with self.engine.connect() as connection:
                connection.execute(sa.text("SELECT 1"))
                return True
        except sa.exc.OperationalError:
            return False

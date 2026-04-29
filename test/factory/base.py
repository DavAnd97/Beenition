import factory
import faker
from sqlalchemy import orm as sa_orm

fake = faker.Faker()
faker.Faker.seed(0)


class BaseSQLAlchemyFactory(factory.alchemy.SQLAlchemyModelFactory):
    class Meta:  # type: ignore
        abstract = True
        sqlalchemy_session_persistence = "flush"

    @classmethod
    def save_db_session(cls, session: sa_orm.Session) -> None:
        cls._meta.sqlalchemy_session = session  # type: ignore

        for cls_attr in vars(cls).values():
            if hasattr(cls_attr, "get_factory"):
                cls_attr.get_factory().save_db_session(session=session)

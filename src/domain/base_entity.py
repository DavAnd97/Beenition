import datetime
import typing as t
import uuid

import pydantic

from src.common.time import utc_now_datetime


class BaseEntityId(pydantic.BaseModel):
    entity_id_prefix: t.ClassVar[str] = ""

    value: uuid.UUID = pydantic.Field(frozen=True)
    prefix: str = pydantic.Field(frozen=True, default_factory=lambda: BaseEntityId.entity_id_prefix)

    def __hash__(self) -> int:
        """Hash the entity id to use it in sets and dictionaries."""
        return hash(str(self.value))

    def __eq__(self, other: "BaseEntityId") -> bool:  # type: ignore
        """Compare two entity ids."""
        return bool(self.value == other.value and self.prefix == other.prefix)

    @classmethod
    def from_string(cls, entity_id: str) -> t.Self:
        prefix, value = entity_id.split("-", maxsplit=1)
        if prefix != cls.entity_id_prefix:
            msg = f"Invalid prefix for {cls.__name__} entity id: {prefix}"
            raise ValueError(msg)
        return cls(value=uuid.UUID(value), prefix=prefix)

    @classmethod
    def from_uuid(cls, value: uuid.UUID) -> t.Self:
        return cls(value=value, prefix=cls.entity_id_prefix)

    @classmethod
    def new(cls) -> t.Self:
        return cls(value=BaseEntityId.generate_uuid(), prefix=cls.entity_id_prefix)

    @staticmethod
    def generate_uuid() -> uuid.UUID:
        """
        Generates a COMB (Combined Ordered and Random) Version 4 UUID.
        This UUID improves database performance when used as a primary key by
        combining time-ordered and random elements.
        """
        # Get time-ordered part from UUID1
        time_ordered_uuid = uuid.uuid1()
        # Get random part from UUID4
        random_uuid = uuid.uuid4()

        # Construct the new UUID combining the time-ordered part and the random part
        return uuid.UUID(
            fields=(
                time_ordered_uuid.time_low,
                time_ordered_uuid.time_mid,
                time_ordered_uuid.time_hi_version,
                random_uuid.clock_seq_hi_variant,
                random_uuid.clock_seq_low,
                random_uuid.node,
            )
        )


T_co = t.TypeVar("T_co", bound=BaseEntityId, covariant=True)


class BaseEntity(pydantic.BaseModel, t.Generic[T_co]):
    model_config = pydantic.ConfigDict(extra="forbid", revalidate_instances="always")
    id: T_co = pydantic.Field(frozen=True, description="Unique identifier of the entity")
    created_at: datetime.datetime = pydantic.Field(default_factory=utc_now_datetime, frozen=True)
    updated_at: datetime.datetime = pydantic.Field(default_factory=utc_now_datetime, frozen=True)
    version: int = pydantic.Field(
        default=1, description="Version of the entity. Used for optimistic locking", frozen=True
    )

    def update_version(self) -> t.Self:
        return self.model_copy(update={"version": self.version + 1})

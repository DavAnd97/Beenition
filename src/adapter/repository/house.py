# ruff : noqa: C901
import datetime
import itertools
import typing as t

import sqlalchemy as sa
import sqlalchemy.orm
from geoalchemy2 import WKTElement
from geoalchemy2.shape import to_shape

from src.adapter.repository import base as base_repository
from src.adapter.repository.db_model import house as db_model_house
from src.domain import house as domain_house
from src.domain import location as domain_location
from src.domain.common import EPCRating, SortBy
from src.domain.file import FileId
from src.domain.house import HoldType, OnTheMarketHouse, TransactionType
from src.domain.location import Location
from src.usecase.protocol.repo.on_the_market_house import POnTheMarketHouseRepo

if t.TYPE_CHECKING:
    from shapely.geometry import point as shapely_point


class HouseRepository(
    base_repository.SQLBaseRepository[
        domain_house.House,
        db_model_house.HouseDBModel,
    ]
):
    _model = db_model_house.HouseDBModel

    @t.override
    def _map_db_model_to_entity(
        self,
        db_entity: db_model_house.HouseDBModel,
        **kwargs: t.Any,
    ) -> domain_house.House:
        return domain_house.House(
            id=domain_house.HouseId.from_uuid(db_entity.id),
            building_id=domain_location.BuildingId.from_uuid(db_entity.building_id),
            house_type=domain_house.HouseType(db_entity.house_type),
            new_build=db_entity.new_build,
            created_at=db_entity.created_at.astimezone(tz=datetime.UTC),
            updated_at=db_entity.updated_at.astimezone(tz=datetime.UTC),
            version=db_entity.version,
            hold_type=domain_house.HoldType(db_entity.hold_type),
        )

    def update_mapping(self, entity: domain_house.House) -> dict[str, t.Any]:
        return {
            "building_id": entity.building_id.value,
            "house_type": entity.house_type,
            "new_build": entity.new_build,
            "hold_type": entity.hold_type,
            "version": entity.version,
        }

    def create_mapping(self, entity: domain_house.House) -> db_model_house.HouseDBModel:
        return self._model(
            id=entity.id.value,
            building_id=entity.building_id.value,
            house_type=entity.house_type.value,
            new_build=entity.new_build,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
            version=entity.version,
            hold_type=entity.hold_type.value,
        )

    def upsert_many(self, entities: t.Iterable[domain_house.House]) -> None:
        batches = itertools.batched(entities, self.MAX_BATCH_SIZE)
        for batch in batches:
            with self.session.begin():
                existing_house_ids = sa.select(self._model.id).where(
                    sa.or_(
                        self._model.id.in_([entity.id.value for entity in batch]),
                        self._model.building_id.in_([entity.building_id.value for entity in batch]),
                    )
                )

                existing_house_ids = {row[0] for row in self.session.execute(existing_house_ids)}

                existing_houses = [
                    entity for entity in batch if entity.id.value in existing_house_ids
                ]

                new_houses = [
                    entity for entity in batch if entity.id.value not in existing_house_ids
                ]

            # Update existing buildings
            self.update_many(existing_houses, allow_none=False)
            # Create new buildings
            self.create_many(new_houses)


class HouseTransactionRepository(
    base_repository.SQLBaseRepository[
        domain_house.HouseTransaction,
        db_model_house.HouseTransactionDBModel,
    ]
):
    _model = db_model_house.HouseTransactionDBModel

    @t.override
    def _map_db_model_to_entity(
        self,
        db_entity: db_model_house.HouseTransactionDBModel,
        **kwargs: t.Any,
    ) -> domain_house.HouseTransaction:
        return domain_house.HouseTransaction(
            id=domain_house.HouseTransactionId.from_uuid(db_entity.id),
            transaction_type=domain_house.TransactionType(db_entity.transaction_type),
            price=db_entity.price,
            currency=domain_house.Currency(db_entity.currency),
            house_id=domain_house.HouseId.from_uuid(db_entity.house_id),
            date=db_entity.date,
            created_at=db_entity.created_at.astimezone(tz=datetime.UTC),
            updated_at=db_entity.updated_at.astimezone(tz=datetime.UTC),
            version=db_entity.version,
        )

    def update_mapping(self, entity: domain_house.HouseTransaction) -> dict[str, t.Any]:
        return {
            "transaction_type": entity.transaction_type,
            "currency": entity.currency,
            "price": entity.price,
            "date": entity.date,
            "version": entity.version,
        }

    def create_mapping(
        self, entity: domain_house.HouseTransaction
    ) -> db_model_house.HouseTransactionDBModel:
        return self._model(
            id=entity.id.value,
            house_id=entity.house_id.value,
            currency=entity.currency,
            transaction_type=entity.transaction_type,
            price=entity.price,
            date=entity.date,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
            version=entity.version,
        )

    def upsert_many(self, entities: t.Iterable[domain_house.HouseTransaction]) -> None:
        batches = itertools.batched(entities, self.MAX_BATCH_SIZE)
        for batch in batches:
            with self.session.begin():
                existing_transaction_ids = sa.select(self._model.id).where(
                    sa.or_(
                        self._model.id.in_([entity.id.value for entity in batch]),
                        sa.tuple_(self._model.house_id, self._model.date, self._model.price).in_(
                            [(entity.house_id.value, entity.date, entity.price) for entity in batch]
                        ),
                    )
                )
                existing_transaction_ids = {
                    row[0] for row in self.session.execute(existing_transaction_ids)
                }

                existing_transactions = [
                    entity for entity in batch if entity.id.value in existing_transaction_ids
                ]
                new_transactions = [
                    entity for entity in batch if entity.id.value not in existing_transaction_ids
                ]

            # Update existing buildings
            self.update_many(existing_transactions, allow_none=False)
            # Create new buildings
            self.create_many(new_transactions)


class AgentRepository(
    base_repository.SQLBaseRepository[
        domain_house.Agent,
        db_model_house.AgentDBModel,
    ]
):
    _model = db_model_house.AgentDBModel

    @t.override
    def _map_db_model_to_entity(
        self,
        db_entity: db_model_house.AgentDBModel,
        **kwargs: t.Any,
    ) -> domain_house.Agent:
        return domain_house.Agent(
            id=domain_house.AgentId.from_uuid(db_entity.id),
            name=db_entity.name,
            phone_contact=db_entity.phone_contact,
            address=db_entity.address,
            logo=FileId.from_uuid(db_entity.logo) if db_entity.logo else None,
            created_at=db_entity.created_at.astimezone(tz=datetime.UTC),
            updated_at=db_entity.updated_at.astimezone(tz=datetime.UTC),
            version=db_entity.version,
        )

    def update_mapping(self, entity: domain_house.Agent) -> dict[str, t.Any]:
        raise NotImplementedError("AgentRepository.update_mapping() is not implemented")

    def create_mapping(self, entity: domain_house.Agent) -> db_model_house.AgentDBModel:
        return self._model(
            id=entity.id.value,
            name=entity.name,
            phone_contact=entity.phone_contact,
            address=entity.address,
            logo=entity.logo.value if entity.logo else None,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
            version=entity.version,
        )


class OnTheMarketRepository(
    base_repository.SQLBaseRepository[
        domain_house.OnTheMarketHouse,
        db_model_house.OnTheMarketHouseDBModel,
    ],
    POnTheMarketHouseRepo,
):
    _model = db_model_house.OnTheMarketHouseDBModel

    @t.override
    def _map_db_model_to_entity(
        self,
        db_entity: db_model_house.OnTheMarketHouseDBModel,
        **kwargs: t.Any,
    ) -> domain_house.OnTheMarketHouse:
        db_location_shape: shapely_point.Point = to_shape(db_entity.location)  # type: ignore
        location = domain_location.Location(
            latitude=db_location_shape.y, longitude=db_location_shape.x
        )

        return domain_house.OnTheMarketHouse(
            id=domain_house.OnTheMarketHouseId.from_uuid(db_entity.id),
            agent_id=domain_house.AgentId.from_uuid(db_entity.agent_id),
            live=db_entity.live,
            address=db_entity.address,
            house_id=domain_house.HouseId.from_uuid(db_entity.house_id)
            if db_entity.house_id
            else None,
            tags=db_entity.tags,
            epc_rating=db_entity.epc_rating,
            description=db_entity.description,
            transaction_type=domain_house.TransactionType(db_entity.transaction_type),
            price=db_entity.price,
            payment_currency=domain_house.Currency(db_entity.payment_currency),
            price_tbd=db_entity.price_tbd,
            payment_duration=domain_house.PaymentDuration(db_entity.payment_duration),
            hold_type=domain_house.HoldType(db_entity.hold_type),
            bedrooms=db_entity.bedrooms,
            bathrooms=db_entity.bathrooms,
            location=location,
            generated_description=db_entity.generated_description,
            site_url=db_entity.site_url or "",
            floor_plan_image=FileId.from_uuid(db_entity.floor_plan_image)
            if db_entity.floor_plan_image
            else None,
            epc_rating_image=FileId.from_uuid(db_entity.epc_rating_image)
            if db_entity.epc_rating_image
            else None,
            created_at=db_entity.created_at.astimezone(tz=datetime.UTC),
            updated_at=db_entity.updated_at.astimezone(tz=datetime.UTC),
            version=db_entity.version,
        )

    def update_mapping(self, entity: domain_house.OnTheMarketHouse) -> dict[str, t.Any]:
        location = WKTElement(f"POINT({entity.location.longitude} {entity.location.latitude})")
        return {
            "agent_id": entity.agent_id.value,
            "live": entity.live,
            "address": entity.address,
            "house_id": entity.house_id,
            "tags": entity.tags,
            "epc_rating": entity.epc_rating,
            "description": entity.description,
            "transaction_type": entity.transaction_type,
            "price": entity.price,
            "payment_currency": entity.payment_currency,
            "price_tbd": entity.price_tbd,
            "payment_duration": entity.payment_duration,
            "hold_type": entity.hold_type,
            "bedrooms": entity.bedrooms,
            "bathrooms": entity.bathrooms,
            "location": location,
            "epc_rating_image": entity.epc_rating_image.value if entity.epc_rating_image else None,
            "version": entity.version,
            "address_searchable": entity.address.to_searchable_string(),
            "site_url": entity.site_url,
            "generated_description": entity.generated_description,
            "floor_plan_image": entity.floor_plan_image.value if entity.floor_plan_image else None,
        }

    def create_mapping(
        self, entity: domain_house.OnTheMarketHouse
    ) -> db_model_house.OnTheMarketHouseDBModel:
        location = WKTElement(f"POINT({entity.location.longitude} {entity.location.latitude})")
        return db_model_house.OnTheMarketHouseDBModel(
            id=entity.id.value,
            agent_id=entity.agent_id.value,
            live=entity.live,
            address=entity.address,
            house_id=entity.house_id,
            tags=entity.tags,
            epc_rating=entity.epc_rating,
            description=entity.description,
            transaction_type=entity.transaction_type,
            price=entity.price,
            payment_currency=entity.payment_currency,
            price_tbd=entity.price_tbd,
            payment_duration=entity.payment_duration,
            hold_type=entity.hold_type,
            bedrooms=entity.bedrooms,
            bathrooms=entity.bathrooms,
            location=location,
            epc_rating_image=entity.epc_rating_image.value if entity.epc_rating_image else None,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
            version=entity.version,
            address_searchable=entity.address.to_searchable_string(),
            site_url=entity.site_url,
            generated_description=entity.generated_description,
            floor_plan_image=entity.floor_plan_image.value if entity.floor_plan_image else None,
        )

    def location_search_radius_meters(
        self, location: Location, radius: float
    ) -> t.Iterator[OnTheMarketHouse]:
        with self.session.begin():
            query = list(
                self.session.query(self._model).filter(
                    self._model.location.ST_DWithin(
                        WKTElement(f"POINT({location.longitude} {location.latitude})"), radius, True
                    )
                )
            )

        return iter([self._map_db_model_to_entity(db_entity=db_entity) for db_entity in query])

    def search(
        self,
        query: str | None,
        location: Location | None,
        min_price: float | None,
        max_price: float | None,
        min_bedrooms: int | None,
        max_bedrooms: int | None,
        epc_rating: list[EPCRating],
        hold_type: HoldType | None,
        sort_by: SortBy,
        transaction_type: TransactionType,
        radius: float = 0.03,
        live: bool = True,  # noqa: FBT001, FBT002
        **kwargs: t.Any,
    ) -> t.Iterator[OnTheMarketHouse]:
        with self.session.begin():
            stmt: sqlalchemy.orm.Query = self.session.query(self._model)

            stmt = stmt.filter(self._model.transaction_type == transaction_type.value)

            if query:
                stmt = stmt.filter(self._model.address_searchable.ilike(f"%{query}%"))

            if location:
                stmt = stmt.filter(
                    self._model.location.ST_DWithin(
                        WKTElement(f"POINT({location.longitude} {location.latitude})"), radius, True
                    )
                )

            if min_price:
                stmt = stmt.filter(self._model.price >= min_price)

            if max_price:
                stmt = stmt.filter(self._model.price <= max_price)

            if min_bedrooms:
                stmt = stmt.filter(self._model.bedrooms >= min_bedrooms)

            if max_bedrooms:
                stmt = stmt.filter(self._model.bedrooms <= max_bedrooms)

            # TODO: EPC # noqa: FIX002, TD003, TD002
            if hold_type:
                stmt = stmt.filter(self._model.hold_type == hold_type.value)

            if sort_by == SortBy.PRICE_ASC:
                stmt = stmt.order_by(self._model.price.asc())
            elif sort_by == SortBy.PRICE_DESC:
                stmt = stmt.order_by(self._model.price.desc())
            elif sort_by == SortBy.NEWEST:
                stmt = stmt.order_by(self._model.created_at.desc())
            elif sort_by == SortBy.OLDEST:
                stmt = stmt.order_by(self._model.created_at.asc())
            elif sort_by == SortBy.MOST_RELEVANT:
                pass
            stmt_results = stmt.all()
            data = [self._map_db_model_to_entity(db_entity=db_entity) for db_entity in stmt_results]

        return iter(data)

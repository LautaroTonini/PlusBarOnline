import json
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path
from typing import Annotated, Self
from unicodedata import combining, normalize

from pydantic import BaseModel, ConfigDict, Field, StrictBool, StrictInt, ValidationError, model_validator
from sqlalchemy import Engine, select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from .database import engine
from .models.catalog import CatalogSeedRun, Product, Promotion
from .schemas.product_admin import MAX_STOCK, Description, ProductCreate, ProductImageUrl, ProductName
from .services.pricing import utc_now


DATA_DIR = Path(__file__).resolve().parents[1] / "data"
CATALOG_VERSION = "plusbar-initial-catalog-v1"


class SeedProduct(ProductCreate):
    description: Description
    image_url: ProductImageUrl
    stock: Annotated[int, Field(ge=0, le=MAX_STOCK, strict=True)]
    is_active: StrictBool


class SeedPromotion(BaseModel):
    model_config = ConfigDict(extra="forbid")

    product_name: ProductName
    discount_percent: Annotated[int, Field(ge=1, le=100, strict=True)]
    starts_in_days: StrictInt
    ends_in_days: StrictInt

    @model_validator(mode="after")
    def validate_period(self) -> Self:
        if self.starts_in_days >= self.ends_in_days:
            raise ValueError("El fin de la promoción debe ser posterior al inicio.")
        return self


class SeedData(BaseModel):
    products: Annotated[list[SeedProduct], Field(min_length=1)]
    promotions: list[SeedPromotion]

    @model_validator(mode="after")
    def validate_references(self) -> Self:
        names = {product.name for product in self.products}
        if len({_normalized(name) for name in names}) != len(self.products):
            raise ValueError("Los nombres de producto deben ser únicos en el catálogo inicial.")
        periods = set()
        for promotion in self.promotions:
            if promotion.product_name not in names:
                raise ValueError(f"La promoción referencia un producto desconocido: {promotion.product_name}.")
            key = (promotion.product_name, promotion.starts_in_days, promotion.ends_in_days)
            if key in periods:
                raise ValueError(f"Hay un período promocional duplicado para {promotion.product_name}.")
            periods.add(key)
        return self


@dataclass(frozen=True)
class SeedSummary:
    products_inserted: int = 0
    products_skipped: int = 0
    promotions_inserted: int = 0
    promotions_skipped: int = 0


def _normalized(value: str) -> str:
    decomposed = normalize("NFD", value.strip().casefold())
    return "".join(character for character in decomposed if not combining(character))


def _identity(name: str, brand: str, category: str) -> tuple[str, str, str]:
    return _normalized(name), _normalized(brand), _normalized(category)


def load_seed_data(data_dir: Path = DATA_DIR) -> SeedData:
    data = {}
    for name in ("products", "promotions"):
        path = data_dir / f"{name}.json"
        with path.open(encoding="utf-8") as file:
            try:
                data[name] = json.load(file, parse_float=Decimal)
            except json.JSONDecodeError as error:
                raise ValueError(f"{path.name}: JSON inválido en línea {error.lineno}, columna {error.colno}.") from error
    return SeedData.model_validate(data)


def _insert_catalog(
    session: Session, data: SeedData, promotions: list[tuple[SeedPromotion, datetime, datetime]],
) -> SeedSummary:
    existing_ids = defaultdict(list)
    identities = select(Product.id, Product.name, Product.brand, Product.category)
    for product_id, name, brand, category in session.execute(identities):
        existing_ids[_identity(name, brand, category)].append(product_id)

    reused = {}
    inserted_products = {}
    for product in data.products:
        matches = existing_ids.get(_identity(product.name, product.brand, product.category), [])
        if len(matches) == 1:
            reused[product.name] = matches[0]
        elif not matches:
            values = product.model_dump()
            values["image_url"] = str(product.image_url)
            inserted_products[product.name] = Product(**values)
    session.add_all(inserted_products.values())
    session.flush()
    product_ids = reused | {name: product.id for name, product in inserted_products.items()}

    # Preserve the effective pricing of existing products with overlapping offers.
    existing_periods = defaultdict(list)
    if reused:
        statement = select(Promotion.product_id, Promotion.starts_at, Promotion.ends_at).where(
            Promotion.product_id.in_(reused.values())
        )
        for product_id, starts_at, ends_at in session.execute(statement):
            existing_periods[product_id].append((starts_at, ends_at))

    promotions_inserted = 0
    for promotion, starts_at, ends_at in promotions:
        product_id = product_ids.get(promotion.product_name)
        if product_id is None or any(
            starts_at < existing_end and existing_start < ends_at
            for existing_start, existing_end in existing_periods[product_id]
        ):
            continue
        session.add(Promotion(
            product_id=product_id, discount_percent=promotion.discount_percent, starts_at=starts_at, ends_at=ends_at,
        ))
        promotions_inserted += 1

    return SeedSummary(
        products_inserted=len(inserted_products),
        products_skipped=len(data.products) - len(inserted_products),
        promotions_inserted=promotions_inserted,
        promotions_skipped=len(data.promotions) - promotions_inserted,
    )


def seed_catalog(
    db_engine: Engine | None = None, *, data_dir: Path = DATA_DIR, at: datetime | None = None,
) -> SeedSummary:
    data = load_seed_data(data_dir)
    at = at if at is not None else utc_now()
    if at.tzinfo is not None:
        at = at.astimezone(timezone.utc).replace(tzinfo=None)
    at = at.replace(microsecond=0)
    promotions = [
        (promotion, at + timedelta(days=promotion.starts_in_days), at + timedelta(days=promotion.ends_in_days))
        for promotion in data.promotions
    ]
    if any(starts_at.year < 1000 for _, starts_at, _ in promotions):
        raise ValueError("Las fechas de promoción deben ser compatibles con MySQL DATETIME.")

    with Session(db_engine if db_engine is not None else engine) as session:
        marker_inserted = False
        try:
            with session.begin():
                # The unique key serializes simultaneous runs and rollback releases the claim.
                session.add(CatalogSeedRun(name=CATALOG_VERSION, started_at=at))
                session.flush()
                marker_inserted = True
                return _insert_catalog(session, data, promotions)
        except IntegrityError:
            if marker_inserted or session.get(CatalogSeedRun, CATALOG_VERSION) is None:
                raise
    return SeedSummary(products_skipped=len(data.products), promotions_skipped=len(data.promotions))


def _print_summary(summary: SeedSummary, errors: int) -> None:
    print(f"Productos: {summary.products_inserted} insertados, {summary.products_skipped} omitidos.")
    print(f"Promociones: {summary.promotions_inserted} insertadas, {summary.promotions_skipped} omitidas.")
    print(f"Errores detectados: {errors}.")


def main() -> int:
    try:
        summary = seed_catalog()
    except ValidationError as error:
        for detail in error.errors(include_input=False, include_context=False, include_url=False):
            location = ".".join(map(str, detail["loc"])) or "catálogo"
            print(f"{location}: {detail['msg']}")
        _print_summary(SeedSummary(), error.error_count())
        return 1
    except (ValueError, OSError, OverflowError) as error:
        print(f"No se pudo cargar el catálogo: {error}")
        _print_summary(SeedSummary(), 1)
        return 1
    except SQLAlchemyError as error:
        args = getattr(getattr(error, "orig", None), "args", ())
        code = args[0] if args and isinstance(args[0], int) else "desconocido"
        print(f"Falló MySQL (código {code}). Revisá la conexión y ejecutá las migraciones con python -m app.seed.")
        _print_summary(SeedSummary(), 1)
        return 1
    finally:
        engine.dispose()
    _print_summary(summary, 0)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

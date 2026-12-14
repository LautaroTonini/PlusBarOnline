import re
import unicodedata
from dataclasses import dataclass
from decimal import Decimal

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from ..models.catalog import Product
from ..schemas.chat import ChatProduct, ChatRecipe, ChatRequest, ChatResponse
from .chat_provider import ProviderSelection
from .chat_recipes import RECIPES
from .pricing import active_discount_query, active_discounts, discounted_price, discounted_price_cents


STOP_WORDS = frozenset("""
al algo bebida bebidas busca buscar busco carta catalogo como con costo cuesta cual cuales cuanto
dame de del disponible disponibles el en es fruta hay ingredientes la las los marca me muestra
necesito opciones o para podes por preparar preparacion precio precios producto productos que
quiero receta recetas recomendacion recomenda recomendar recomendas recomienda sin sobre stock
tenes tienen un una uno y alcohol alcoholica alcoholico coctel cocteles caracteristicas informacion
anterior ese esa eso otro otra algun alguna barato barata economica economico presupuesto hasta
maximo menos pesos ars promocion promociones oferta ofertas descuento descuentos sale vigente vigentes
solo solamente activos activas actual actuales hay esten estan alternativa alternativas
""".split())
RECIPE_WORDS = {"receta", "recetas", "ingredientes", "preparar", "preparacion", "prepara", "coctel", "cocteles", "trago", "tragos"}
CATALOG_WORDS = {"catalogo", "producto", "productos", "marca", "stock", "precio", "precios", "cuesta",
                 "caracteristicas", "disponible", "disponibles", "recomendacion", "recomendas", "recomenda"}
ALCOHOL_FREE = re.compile(
    r"\b(sin alcohol|sin licor|no alcoholic[oa]s?|mocktails?|menor(?:es)?|ninos?|adolescentes?|"
    r"(?:tengo|(?:para|de) una persona de) (?:[1-9]|1[0-7]) anos?)\b"
)
RESPONSIBLE_LIMIT = re.compile(r"\b(emborrachar\w*|borracher\w*|consumo excesivo|alcohol y manejar|beber y conducir)\b")
FOLLOW_UP = re.compile(
    r"\b(ese|esa|eso|esos|esas|el anterior|la anterior|lo anterior|ingredientes lleva|"
    r"otra opcion|alternativa|algo mas|mas barato|mas economico|y si|y sin alcohol)\b"
)
BUDGET = re.compile(
    r"\b(?:presupuesto(?:\s+es)?(?:\s+de)?|hasta|menos\s+de|maximo(?:\s+de)?|tengo(?=\s+(?:ars|\$)))\s*"
    r"(?:ars\s*)?\$?\s*(\d{1,3}(?:\.\d{3})+|\d{1,8})(?:,(\d{1,2}))?"
    r"\b(?![.,]\d)(?:\s+(mil)\b)?"
)
PREFERENCE_WORDS = {
    "citrico": {"citrico", "citrica", "acido", "acida", "lima", "limon", "naranja"},
    "dulce": {"dulce", "dulces", "almibar", "azucar"},
    "amargo": {"amargo", "amarga", "amargos", "amargas"},
    "refrescante": {"fresco", "fresca", "refrescante", "refrescantes"},
    "herbal": {"menta", "herbal", "hierbas"},
    "frutal": {"frutal", "frutales", "fruta", "frutas"},
    "con_gas": {"espumoso", "espumosa", "burbujas"},
}
PUBLIC_CATEGORIES = {
    "cervezas": "cerveza", "vinos": "vino", "whiskies": "whisky", "vodkas": "vodka",
    "gins": "gin", "rones": "ron", "fernets y aperitivos": "aperitivo",
    "tequilas": "tequila", "licores": "licor", "sin alcohol": "sin_alcohol",
    "tonicas": "tonica", "destilados": "destilado",
}
PROMOTION_WORDS = {"promocion", "promociones", "oferta", "ofertas", "descuento", "descuentos"}
STANDALONE_INTENTS = RECIPE_WORDS | PROMOTION_WORDS | {"catalogo", "productos"}
MAX_PROVIDER_PRODUCTS = 6


def fold(text: str) -> str:
    return "".join(character for character in unicodedata.normalize("NFD", text.casefold())
                   if not unicodedata.combining(character))


def keywords(text: str) -> list[str]:
    return list(dict.fromkeys(word for word in re.findall(r"\b[a-z0-9]{3,}\b", fold(text))
                              if word not in STOP_WORDS))[:6]


def fetch_candidates(
    session: Session, words: list[str], alcohol_allowed: bool,
    budget: Decimal | None = None, promotions_only: bool = False,
) -> list[Product]:
    statement = select(Product).where(Product.is_active.is_(True), Product.stock > 0)
    if not alcohol_allowed:
        statement = statement.where(Product.is_alcoholic.is_(False))
    if budget is not None or promotions_only:
        promotions = active_discount_query().subquery()
        discount = func.coalesce(promotions.c.discount_percent, 0)
        statement = statement.outerjoin(promotions, promotions.c.product_id == Product.id)
        if budget is not None:
            statement = statement.where(discounted_price_cents(discount) <= int(budget * 100))
        if promotions_only:
            statement = statement.where(discount > 0)
    fields = (Product.name, Product.brand, Product.category, Product.description)
    if words:
        matching = or_(*(func.lower(field).contains(word, autoescape=True) for word in words for field in fields))
        matches = list(session.scalars(statement.where(matching).order_by(Product.id).limit(80)))
        # SQLite LOWER does not normalize accents. Bound the fallback rather than scanning the catalog.
        if not matches:
            matches = list(session.scalars(statement.order_by(Product.id).limit(80)))
        ranked = []
        for product in matches:
            names = fold(product.name)
            tags = fold(f"{product.brand} {product.category}")
            description = fold(product.description or "")
            score = sum(3 if word in names else 1 if word in tags or word in description else 0 for word in words)
            if score:
                ranked.append((score, product))
        ranked.sort(key=lambda item: (-item[0], item[1].id))
        return [item[1] for item in ranked[:12]]
    return list(session.scalars(statement.order_by(Product.name, Product.id).limit(12)))


def live_products(
    session: Session, ids: list[int], alcohol_allowed: bool,
    budget: Decimal | None = None, promotions_only: bool = False,
) -> list[ChatProduct]:
    if not ids:
        return []
    statement = select(Product).where(Product.id.in_(ids), Product.is_active.is_(True), Product.stock > 0)
    if not alcohol_allowed:
        statement = statement.where(Product.is_alcoholic.is_(False))
    products = {product.id: product for product in session.scalars(statement)}
    discounts = active_discounts(session, products)
    matches = [
        ChatProduct(
            id=product.id, name=product.name, brand=product.brand, category=product.category,
            description=product.description, image_url=product.image_url, is_alcoholic=product.is_alcoholic,
            price=discounted_price(product.price, discounts.get(product.id, 0)),
            discount_percent=discounts.get(product.id, 0),
        )
        for product_id in ids if (product := products.get(product_id)) is not None
    ]
    return [item for item in matches if (budget is None or item.price <= budget)
            and (not promotions_only or item.discount_percent > 0)]


def extract_budget(question: str) -> Decimal | None:
    match = BUDGET.search(question)
    if not match:
        return None
    whole, cents, thousand = match.groups()
    amount = Decimal(f"{whole.replace('.', '')}.{cents or '0'}")
    if thousand:
        amount *= 1_000
    return min(amount, Decimal("10000000"))


@dataclass
class ChatContext:
    provider_allowed: bool
    alcohol_allowed: bool
    responsible_limit: bool
    product_ids: tuple[int, ...]
    recipes: dict[str, ChatRecipe]
    budget: Decimal | None = None
    promotions_only: bool = False
    preferences: tuple[str, ...] = ()

    @property
    def provider_product_ids(self) -> tuple[int, ...]:
        return self.product_ids[:MAX_PROVIDER_PRODUCTS]

    def provider_payload(self) -> dict:
        # User text and numeric inputs stay local.
        return {
            "catalog_candidate_ids": list(self.provider_product_ids),
            "recipe_ids": list(self.recipes),
            "preferences": list(self.preferences),
            "alcohol_allowed": self.alcohol_allowed,
            "budget_applied": self.budget is not None,
            "promotions_only": self.promotions_only,
        }

    def available_products(self, session: Session, ids: list[int]) -> list[ChatProduct]:
        return live_products(session, ids, self.alcohol_allowed, self.budget, self.promotions_only)


def prepare_chat(session: Session, request: ChatRequest, adult: bool) -> ChatContext:
    question = fold(request.message)
    history = [fold(item) for item in reversed(request.recent_questions)]
    previous = next((item for item in history if keywords(BUDGET.sub("", item))
                     or STANDALONE_INTENTS.intersection(re.findall(r"\b[a-z]+\b", item))), "")
    words = keywords(BUDGET.sub("", question))
    current_intents = STANDALONE_INTENTS.intersection(re.findall(r"\b[a-z]+\b", question))
    follow_up = bool(FOLLOW_UP.search(question) or (not words and not current_intents))
    contextual = f"{previous} {question}" if follow_up else question
    recent_alcohol_free = follow_up and any(ALCOHOL_FREE.search(item) for item in history)
    alcohol_allowed = adult and not (ALCOHOL_FREE.search(contextual) or recent_alcohol_free)
    limited = bool(RESPONSIBLE_LIMIT.search(contextual))
    if limited:
        return ChatContext(adult, False, True, (), {})

    intent_words = set(re.findall(r"\b[a-z]+\b", contextual))
    terms = keywords(BUDGET.sub("", contextual))
    budget = extract_budget(question)
    if budget is None and follow_up:
        budget = next((amount for item in history if (amount := extract_budget(item)) is not None), None)
    promotions_only = bool(intent_words & PROMOTION_WORDS)
    preferences = tuple(label for label, synonyms in PREFERENCE_WORDS.items() if intent_words & synonyms)
    allowed_recipes = [entry for entry in RECIPES if alcohol_allowed or not entry.is_alcoholic]
    matches = [entry for entry in allowed_recipes if any(
        term in fold(f"{entry.name} {' '.join(entry.ingredients)}") for term in terms
    )]
    exact_recipe = any(fold(entry.name) in contextual for entry in allowed_recipes)
    wants_recipe = bool(intent_words & RECIPE_WORDS) or (
        (exact_recipe or preferences) and not intent_words & (CATALOG_WORDS | PROMOTION_WORDS)
    )
    recipes = (matches or allowed_recipes) if wants_recipe else []
    product_words = (
        [word for word in keywords(" ".join(ingredient for recipe in recipes[:2] for ingredient in recipe.ingredients))
         if not word.isdecimal() and word not in {"jugo", "hielo", "gusto", "rodaja"}]
        if recipes else terms
    )
    products = fetch_candidates(session, product_words, alcohol_allowed, budget, promotions_only) if (
        wants_recipe or terms or intent_words & CATALOG_WORDS or ALCOHOL_FREE.search(contextual)
        or promotions_only or budget is not None
    ) else []
    return ChatContext(
        adult, alcohol_allowed, limited,
        tuple(product.id for product in products),
        {recipe.id: recipe for recipe in recipes},
        budget, promotions_only, preferences,
    )


def chat_response(
    session: Session, context: ChatContext, selection: ProviderSelection | None, provider_failed: bool,
) -> ChatResponse:
    if context.responsible_limit:
        return ChatResponse(
            answer="Puedo sugerirte una bebida sin alcohol. Evitá el consumo excesivo y no conduzcas después de beber.",
            recipes=[RECIPES[0]], products=[],
        )
    recipe_ids = list(context.recipes) if selection is None else selection.recipe_ids
    product_ids = context.product_ids if selection is None else selection.product_ids
    recipe_ids = [key for key in dict.fromkeys(recipe_ids) if key in context.recipes][:2]
    product_ids = [key for key in dict.fromkeys(product_ids) if key in context.product_ids][:3]
    recipes = [context.recipes[key] for key in recipe_ids]
    products = context.available_products(session, product_ids)
    if recipes:
        answer = "Estas preparaciones te pueden servir. Los productos sugeridos se consultan por separado en el catálogo."
    elif products:
        answer = "Estas opciones coinciden con tu consulta y están disponibles al momento de responder."
    else:
        answer = "No encontré coincidencias disponibles. Probá con un ingrediente, una marca o una categoría."
    if not context.alcohol_allowed:
        answer += " Las sugerencias se limitan a opciones sin alcohol."
    elif any(recipe.is_alcoholic for recipe in recipes) or any(product.is_alcoholic for product in products):
        answer += " Si elegís alcohol, consumilo con moderación."
    return ChatResponse(answer=answer, recipes=recipes, products=products, provider_unavailable=provider_failed)

import re
import unicodedata
from dataclasses import dataclass

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from ..models.catalog import Product
from ..schemas.chat import ChatProduct, ChatRecipe, ChatRequest, ChatResponse
from .chat_provider import ProviderSelection
from .chat_recipes import RECIPES
from .pricing import active_discounts, discounted_price


STOP_WORDS = frozenset("""
al algo bebida bebidas busca buscar busco carta catalogo como con costo cuesta cual cuales cuanto
dame de del disponible disponibles el en es fruta hay ingredientes la las los marca me muestra
necesito opciones o para podes por preparar preparacion precio precios producto productos que
quiero receta recetas recomendacion recomenda recomendar recomendas recomienda sin sobre stock
tenes tienen un una uno y alcohol alcoholica alcoholico coctel cocteles caracteristicas informacion
""".split())
RECIPE_WORDS = {"receta", "recetas", "ingredientes", "preparar", "preparacion", "prepara", "coctel", "cocteles", "trago", "tragos"}
CATALOG_WORDS = {"catalogo", "producto", "productos", "marca", "stock", "precio", "precios", "cuesta",
                 "caracteristicas", "disponible", "disponibles", "recomendacion", "recomendas", "recomenda"}
ALCOHOL_FREE = re.compile(
    r"\b(sin alcohol|sin licor|no alcoholic[oa]s?|mocktails?|menor(?:es)?|ninos?|adolescentes?|"
    r"(?:tengo|(?:para|de) una persona de) (?:[1-9]|1[0-7]) anos?)\b"
)
RESPONSIBLE_LIMIT = re.compile(r"\b(emborrachar\w*|borracher\w*|consumo excesivo|alcohol y manejar|beber y conducir)\b")
FOLLOW_UP = re.compile(r"\b(ese|esa|eso|esos|esas|el anterior|la anterior|lo anterior|ingredientes lleva)\b")


def fold(text: str) -> str:
    return "".join(character for character in unicodedata.normalize("NFD", text.casefold())
                   if not unicodedata.combining(character))


def keywords(text: str) -> list[str]:
    return list(dict.fromkeys(word for word in re.findall(r"\b[a-z0-9]{3,}\b", fold(text))
                              if word not in STOP_WORDS))[:6]


def fetch_candidates(session: Session, words: list[str], alcohol_allowed: bool) -> list[Product]:
    statement = select(Product).where(Product.is_active.is_(True), Product.stock > 0)
    if not alcohol_allowed:
        statement = statement.where(Product.is_alcoholic.is_(False))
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


def live_products(session: Session, ids: list[int], alcohol_allowed: bool) -> list[ChatProduct]:
    if not ids:
        return []
    statement = select(Product).where(Product.id.in_(ids), Product.is_active.is_(True), Product.stock > 0)
    if not alcohol_allowed:
        statement = statement.where(Product.is_alcoholic.is_(False))
    products = {product.id: product for product in session.scalars(statement)}
    discounts = active_discounts(session, products)
    return [
        ChatProduct(
            id=product.id, name=product.name, brand=product.brand, category=product.category,
            description=product.description, is_alcoholic=product.is_alcoholic,
            price=discounted_price(product.price, discounts.get(product.id, 0)),
            discount_percent=discounts.get(product.id, 0),
        )
        for product_id in ids if (product := products.get(product_id)) is not None
    ]


@dataclass
class ChatContext:
    request: ChatRequest
    alcohol_allowed: bool
    responsible_limit: bool
    products: dict[int, str]
    recipes: dict[str, ChatRecipe]

    def provider_payload(self) -> dict:
        return {
            "question": self.request.message,
            "recent_questions": self.request.recent_questions,
            "products": self.products,
            "recipes": {key: item.name for key, item in self.recipes.items()},
        }


def prepare_chat(session: Session, request: ChatRequest, adult: bool) -> ChatContext:
    question = fold(request.message)
    previous = fold(request.recent_questions[-1]) if request.recent_questions else ""
    words = keywords(question)
    contextual = f"{previous} {question}" if FOLLOW_UP.search(question) or not words else question
    alcohol_allowed = adult and not ALCOHOL_FREE.search(contextual)
    limited = bool(RESPONSIBLE_LIMIT.search(contextual))
    if limited:
        return ChatContext(request, False, True, {}, {})

    intent_words = set(re.findall(r"\b[a-z]+\b", contextual))
    terms = keywords(contextual)
    allowed_recipes = [entry for entry in RECIPES if alcohol_allowed or not entry.is_alcoholic]
    matches = [entry for entry in allowed_recipes if any(
        term in fold(f"{entry.name} {' '.join(entry.ingredients)}") for term in terms
    )]
    exact_recipe = any(fold(entry.name) in contextual for entry in allowed_recipes)
    wants_recipe = bool(intent_words & RECIPE_WORDS) or (exact_recipe and not intent_words & CATALOG_WORDS)
    recipes = (matches or allowed_recipes) if wants_recipe else []
    product_words = (
        [word for word in keywords(" ".join(ingredient for recipe in recipes[:2] for ingredient in recipe.ingredients))
         if not word.isdecimal() and word not in {"jugo", "hielo", "gusto", "rodaja"}]
        if recipes else terms
    )
    products = fetch_candidates(session, product_words, alcohol_allowed) if (
        wants_recipe or terms or intent_words & CATALOG_WORDS or ALCOHOL_FREE.search(contextual)
    ) else []
    return ChatContext(
        request, alcohol_allowed, limited,
        {product.id: f"{product.name} / {product.brand} / {product.category}" for product in products},
        {recipe.id: recipe for recipe in recipes},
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
    product_ids = list(context.products) if selection is None else selection.product_ids
    recipe_ids = [key for key in dict.fromkeys(recipe_ids) if key in context.recipes][:2]
    product_ids = [key for key in dict.fromkeys(product_ids) if key in context.products][:3]
    recipes = [context.recipes[key] for key in recipe_ids]
    products = live_products(session, product_ids, context.alcohol_allowed)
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

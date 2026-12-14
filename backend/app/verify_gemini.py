import asyncio

from .config import settings
from .services.chat_provider import ProviderUnavailable
from .services.gemini_provider import GeminiProvider


def main() -> int:
    if not settings.gemini_api_key:
        print("Configurá GEMINI_API_KEY en el backend para verificar el modelo.")
        return 1
    try:
        name = asyncio.run(GeminiProvider(settings).verify_model())
    except ProviderUnavailable:
        print("No se pudo verificar el modelo en Gemini. Revisá la clave, el modelo y los límites del proyecto.")
        return 1
    print(f"Modelo disponible para generar contenido: {name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

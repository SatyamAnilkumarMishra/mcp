from config.settings import settings
from target.base import BaseTarget
from target.providers import GeminiTarget, OpenAICompatibleTarget


def get_model_target(provider: str, model_name: str, **overrides) -> BaseTarget:
    provider = provider.lower().strip()

    if provider == "gemini":
        extra = {k: v for k, v in overrides.items() if k != "api_key"}
        return GeminiTarget(
            model_name=model_name,
            api_key=overrides.get("api_key", settings.gemini_api_key),
            **extra,
        )

    if provider in ("openai-compatible", "openai"):
        default_key = settings.groq_api_key if provider == "openai-compatible" else settings.openai_api_key
        default_url = settings.groq_base_url if provider == "openai-compatible" else settings.openai_base_url
        extra = {k: v for k, v in overrides.items() if k not in ("api_key", "base_url")}
        return OpenAICompatibleTarget(
            model_name=model_name,
            api_key=overrides.get("api_key", default_key),
            base_url=overrides.get("base_url", default_url),
            **extra,
        )

    raise ValueError(f"Unknown provider: {provider}")

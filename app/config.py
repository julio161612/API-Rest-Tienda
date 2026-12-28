"""Configuración de la app, leída de variables de entorno o del archivo .env."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Ajustes de la app. Cada atributo se puede cambiar con una variable de entorno."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "sqlite:///./tienda.db"
    api_key: str = ""  # vacía = la API rechaza todas las peticiones protegidas


@lru_cache
def get_settings() -> Settings:
    """Devuelve la configuración. Se crea una sola vez y después se reutiliza."""
    return Settings()

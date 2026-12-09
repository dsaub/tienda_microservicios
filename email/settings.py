from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict
import requests
import os
import logging
import json

logger = logging.getLogger(__name__)

def leer_secreto() -> dict:
    logger.info("Retrieving data from Hashicorp Vault...")
    url = os.environ["VAULT_ADDR"]
    secret_path = os.environ["VAULT_SECRET_PATH"]

    login = requests.post(
        f"{url}/v1/auth/approle/login",
        json={
            "role_id": role_id,
            "secret_id": secret_id
        },
        timeout = 5
    )
    login.raise_for_status()
    token = login.json()["auth"]["client_token"]
    logger.debug(f"TOKEN: {token}")

    respuesta = requests.get(
        f"{url}/v1/secret/data/{secret_path}",
        headers = {
            "X-Vault-Token": token
        },
        timeout=5
    )
    respuesta.raise_for_status()
    datos = respuesta.json()["data"]["data"]
    logging.debug(f"Datos: {json.dumps(datos)}")

    return datos
class Settings(BaseSettings):
    model_config = SettingsConfigDict(extra="ignore", frozen=True)

    redis_host: str = Field(min_length=1)
    redis_port: int = Field(default=6379, ge=1, le=65535)
    brand_name: str = Field(min_length=1)
    smtp_host: str = Field(min_length=1)
    smtp_port: str = Field(min_length=1)
    smtp_from: str = Field(min_length=1)
    smtp_user: str = Field(min_length=1)
    smtp_password: str = Field(min_length=1)
    smtp_ssl: bool = Field(default=False)
    smtp_tls: bool = Field(default=True)
    debug: bool = Field(default=False)
settings = Settings(**leer_secreto())
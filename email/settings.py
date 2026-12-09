from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict
from python_vault import VaultClient
import os

VAULT_ADDR = os.environ.get("VAULT_ADDR", "https://vault.elordenador.org")
VAULT_ROLE_ID = os.environ.get("ROLE_ID", "")
VAULT_SECRET_ID = os.environ.get("SECRET_ID", "")
VAULT_SECRET_PATH = os.environ.get("SECRET_PATH", "")

def load_vars():
    vault = VaultClient(
        vault_addr=VAULT_ADDR,
        vault_role_id=VAULT_ROLE_ID,
        vault_secret_id=VAULT_SECRET_ID,
        vault_mount=os.environ.get("VAULT_MOUNT", "secret")
    )

    # read_secret devuelve la respuesta completa de hvac; el secreto KV v2 está en data.data
    secret = vault.read_secret(VAULT_SECRET_PATH)["data"]["data"]
    # Acepta claves en mayúsculas (SMTP_HOST) o minúsculas (smtp_host)
    return {key.lower(): value for key, value in secret.items()}
    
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

settings = Settings(**load_vars())
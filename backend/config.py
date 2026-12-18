import os
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=(".env", ".env.local"), extra="ignore")

    databricks_host: str = ""
    databricks_http_path: str = ""
    databricks_token: str = ""
    catalog: str = "aiagenticdemo"
    schema_gold: str = "stars_gold"
    schema_silver: str = "stars_silver"
    schema_bronze: str = "stars_bronze"

    twilio_account_sid: str = ""
    twilio_auth_token: str = ""
    twilio_from_number: str = ""

    sendgrid_api_key: str = ""
    sendgrid_from_email: str = ""

    anthropic_api_key: str = ""
    anthropic_model: str = "claude-haiku-4-5"

    app_base_url: str = ""

    @property
    def gold(self) -> str:
        return f"{self.catalog}.{self.schema_gold}"

    @property
    def silver(self) -> str:
        return f"{self.catalog}.{self.schema_silver}"

    @property
    def bronze(self) -> str:
        return f"{self.catalog}.{self.schema_bronze}"


settings = Settings()
if settings.databricks_host and not settings.databricks_host.startswith("http"):
    settings.databricks_host = "https://" + settings.databricks_host

_sdk_cfg = None

# Token of the signed-in viewer, forwarded by Databricks Apps (on-behalf-of-user auth).
import contextvars
user_token: contextvars.ContextVar[str] = contextvars.ContextVar("user_token", default="")


def databricks_token() -> str:
    """PAT from env if set; else the signed-in viewer's token (Databricks Apps
    user authorization); else an OAuth token for the app's service principal."""
    global _sdk_cfg
    if settings.databricks_token:
        return settings.databricks_token
    if user_token.get():
        return user_token.get()
    if not os.environ.get("DATABRICKS_CLIENT_ID"):
        return ""  # not running as a Databricks App: no service principal to use
    try:
        if _sdk_cfg is None:
            from databricks.sdk.core import Config
            _sdk_cfg = Config(host=settings.databricks_host or None)
        auth = _sdk_cfg.authenticate().get("Authorization", "")
        return auth[7:] if auth.startswith("Bearer ") else ""
    except Exception:
        return ""

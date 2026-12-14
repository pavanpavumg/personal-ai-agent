from functools import lru_cache
import json
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_env: str = "development"
    frontend_origin: str = "http://localhost:5173"
    database_url: str = "sqlite:///./assistant.db"
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"
    google_client_id: str = ""
    google_client_secret: str = ""
    google_redirect_uri: str = "http://localhost:8000/auth/google/callback"
    google_scopes: str = "https://www.googleapis.com/auth/gmail.readonly,https://www.googleapis.com/auth/gmail.modify,https://www.googleapis.com/auth/gmail.send"
    gmail_poll_seconds: int = 45
    mcp_server_command: str = ""
    mcp_server_args_json: str = "[]"
    mcp_server_env_json: str = "{}"
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    @property
    def scopes(self): return [x.strip() for x in self.google_scopes.split(",") if x.strip()]
    @property
    def mcp_args(self):
        try: return json.loads(self.mcp_server_args_json)
        except Exception: return []
    @property
    def mcp_env(self):
        try: return json.loads(self.mcp_server_env_json)
        except Exception: return {}

@lru_cache
def get_settings(): return Settings()

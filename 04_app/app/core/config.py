from typing import Literal
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file='.env', extra='ignore')
    app_name: str = 'Rent the Runway Analytics'
    app_env: str = 'development'
    data_mode: Literal['demo', 'warehouse'] = 'demo'
    database_url: str = ''
    app_timezone: str = 'UTC'
    log_level: str = 'INFO'


settings = Settings()

from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file='.env', env_file_encoding='utf-8', extra='ignore')

    mysql_host: str = 'localhost'
    mysql_port: int = 3306
    mysql_db: str = 'transport_fleet'
    mysql_user: str = 'root'
    mysql_password: str = 'changeme'

    database_folder: str = r"C:\Users\Sebbi Kankondi\Documents\property\transport_fleet\database"
    process_interval_minutes: int = 10
    cleanup_interval_minutes: int = 60

    @property
    def sqlalchemy_database_uri(self) -> str:
        return (
            f"mysql+pymysql://{self.mysql_user}:{self.mysql_password}"
            f"@{self.mysql_host}:{self.mysql_port}/{self.mysql_db}?charset=utf8mb4"
        )

    @property
    def incoming_folder(self) -> Path:
        return Path(self.database_folder)


settings = Settings()

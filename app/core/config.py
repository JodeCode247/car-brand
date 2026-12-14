from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # MAIL_USERNAME: str
    # MAIL_PASSWORD: str
    # MAIL_PORT: str
    # MAIL_SERVER: str
    # MAIL_FROM: str

    # RABBITMQ_URL: str
    # KAFKA_URL: str
    # BROKER: str
    DOMAIN_NAME: str

    SECRET: str
    ENVIRONMENT: str

    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_MINUTES: int = 1500

    DATABASE_URL: str
    # LOCAL_DB:str

    # AWS_ACCESS_KEY_ID: str
    # AWS_SECRET_ACCESS_KEY: str
    # AWS_REGION: str
    # AWS_BUCKET_NAME: str
    PAYSTACK_SECRET_KEY:str

    STORAGE_TYPE: str = "cloudinary"

    PROJECT_NAME: str = "Buy It Marketplace API"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
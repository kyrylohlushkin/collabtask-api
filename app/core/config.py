import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    """
    Клас конфігурації додатка.
    Централізує всі налаштування, дозволяючи використовувати значення за замовчуванням,
    якщо відповідні змінні не вказані у файлі .env.
    """
    PROJECT_NAME: str = os.getenv("PROJECT_NAME", "CollabTask API")
    DATABASE_URL: str = os.getenv("DATABASE_URL")
    SECRET_KEY: str = os.getenv("SECRET_KEY", "secret")
    ALGORITHM: str = os.getenv("ALGORITHM", "HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", 30))


settings = Settings()

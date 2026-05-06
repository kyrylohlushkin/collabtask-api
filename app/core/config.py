import os
from dotenv import load_dotenv

# Load environment variables from .env file into os.environ
load_dotenv()


class Settings:
    """
    Application configuration logic using environment variables with sensible defaults.
    """
    PROJECT_NAME: str = os.getenv("PROJECT_NAME", "CollabTask API")

    # Required: Ensure DATABASE_URL is defined in the environment
    DATABASE_URL: str = os.getenv("DATABASE_URL")

    # Security & JWT configuration
    SECRET_KEY: str = os.getenv("SECRET_KEY", "secret")
    ALGORITHM: str = os.getenv("ALGORITHM", "HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", 30))


# Global settings instance for DI or direct import across the app
settings = Settings()

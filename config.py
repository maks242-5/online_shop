import os
from dotenv import load_dotenv

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
load_dotenv(os.path.join(BASE_DIR, ".env"))


class Config:
    """Базовая конфигурация приложения."""

    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key-change-me")

    # Если DATABASE_URL не задан — используем локальный SQLite файл,
    # чтобы проект можно было запустить сразу, без установки Postgres.
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL",
        "sqlite:///" + os.path.join(BASE_DIR, "instance", "shop.db"),
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    PRODUCTS_PER_PAGE = int(os.environ.get("PRODUCTS_PER_PAGE", 12))
    UPLOAD_FOLDER = os.path.join(BASE_DIR, "app", "static", "img", "products")
    MAX_CONTENT_LENGTH = 8 * 1024 * 1024  # 8 MB на загрузку файла

    WTF_CSRF_ENABLED = True

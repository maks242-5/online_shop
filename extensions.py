"""
Здесь создаются экземпляры расширений Flask.
Вынесено в отдельный файл, чтобы избежать циклических импортов
между app/__init__.py, models.py и файлами routes.py в блюпринтах.
"""
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_migrate import Migrate
from flask_wtf import CSRFProtect

db = SQLAlchemy()
login_manager = LoginManager()
migrate = Migrate()
csrf = CSRFProtect()

login_manager.login_view = "auth.login"
login_manager.login_message = "Пожалуйста, войдите в аккаунт, чтобы продолжить."
login_manager.login_message_category = "info"

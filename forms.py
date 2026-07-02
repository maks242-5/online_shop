from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, IntegerField, SubmitField
from wtforms.validators import DataRequired, Email, Length, EqualTo, Optional, NumberRange


class RegisterForm(FlaskForm):
    username = StringField("Имя пользователя", validators=[DataRequired(), Length(3, 50)])
    email = StringField("Email", validators=[DataRequired(), Email(), Length(max=100)])
    age = IntegerField("Возраст", validators=[Optional(), NumberRange(min=14, max=120)])
    password = PasswordField("Пароль", validators=[DataRequired(), Length(min=6, message="Минимум 6 символов")])
    password_confirm = PasswordField(
        "Повторите пароль",
        validators=[DataRequired(), EqualTo("password", message="Пароли не совпадают")],
    )
    submit = SubmitField("Зарегистрироваться")


class LoginForm(FlaskForm):
    email = StringField("Email", validators=[DataRequired(), Email()])
    password = PasswordField("Пароль", validators=[DataRequired()])
    submit = SubmitField("Войти")


class ProfileForm(FlaskForm):
    username = StringField("Имя пользователя", validators=[DataRequired(), Length(3, 50)])
    phone = StringField("Телефон", validators=[Optional(), Length(max=30)])
    age = IntegerField("Возраст", validators=[Optional(), NumberRange(min=14, max=120)])
    submit = SubmitField("Сохранить")


class AddressForm(FlaskForm):
    full_name = StringField("ФИО получателя", validators=[DataRequired(), Length(max=120)])
    phone = StringField("Телефон", validators=[DataRequired(), Length(max=30)])
    city = StringField("Город", validators=[DataRequired(), Length(max=80)])
    street = StringField("Улица, дом, квартира", validators=[DataRequired(), Length(max=160)])
    postal_code = StringField("Почтовый индекс", validators=[Optional(), Length(max=20)])
    submit = SubmitField("Сохранить адрес")

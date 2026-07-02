from datetime import datetime

from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

from app.extensions import db


# ---------------------------------------------------------------------------
# Пользователи и адреса
# ---------------------------------------------------------------------------

class User(db.Model, UserMixin):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False, index=True)
    email = db.Column(db.String(100), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="customer")  # customer | admin
    age = db.Column(db.Integer, nullable=True)
    phone = db.Column(db.String(30), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    addresses = db.relationship("Address", backref="user", lazy=True, cascade="all, delete-orphan")
    orders = db.relationship("Order", backref="user", lazy=True)
    reviews = db.relationship("Review", backref="user", lazy=True)
    cart_items = db.relationship("CartItem", backref="user", lazy=True, cascade="all, delete-orphan")
    wishlist_items = db.relationship("WishlistItem", backref="user", lazy=True, cascade="all, delete-orphan")

    def set_password(self, raw_password):
        self.password_hash = generate_password_hash(raw_password)

    def check_password(self, raw_password):
        return check_password_hash(self.password_hash, raw_password)

    @property
    def is_admin(self):
        return self.role == "admin"

    def __repr__(self):
        return f"<User {self.username}>"


class Address(db.Model):
    __tablename__ = "addresses"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    full_name = db.Column(db.String(120), nullable=False)
    phone = db.Column(db.String(30), nullable=False)
    city = db.Column(db.String(80), nullable=False)
    street = db.Column(db.String(160), nullable=False)
    postal_code = db.Column(db.String(20), nullable=True)
    is_default = db.Column(db.Boolean, default=False)

    def __repr__(self):
        return f"<Address {self.city}, {self.street}>"


# ---------------------------------------------------------------------------
# Каталог: категории, товары, варианты (PIM)
# ---------------------------------------------------------------------------

class Category(db.Model):
    __tablename__ = "categories"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    slug = db.Column(db.String(120), unique=True, nullable=False, index=True)
    parent_id = db.Column(db.Integer, db.ForeignKey("categories.id"), nullable=True)

    children = db.relationship("Category", backref=db.backref("parent", remote_side=[id]))
    products = db.relationship("Product", backref="category", lazy=True)

    def __repr__(self):
        return f"<Category {self.name}>"


class Product(db.Model):
    __tablename__ = "products"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)  # product_name в старой схеме
    slug = db.Column(db.String(180), unique=True, nullable=False, index=True)
    description = db.Column(db.Text, nullable=True)
    brand = db.Column(db.String(80), nullable=True)
    country = db.Column(db.String(20), nullable=True)  # product_country
    base_price = db.Column(db.Integer, nullable=False, default=0)  # product_price, в копейках/центах
    category_id = db.Column(db.Integer, db.ForeignKey("categories.id"), nullable=True)
    seller_name = db.Column(db.String(120), nullable=True, default="TEMA Store")
    is_active = db.Column(db.Boolean, default=True)
    is_featured = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    variants = db.relationship("ProductVariant", backref="product", lazy=True, cascade="all, delete-orphan")
    images = db.relationship("ProductImage", backref="product", lazy=True, cascade="all, delete-orphan")
    reviews = db.relationship("Review", backref="product", lazy=True, cascade="all, delete-orphan")

    @property
    def price_display(self):
        return f"{self.base_price / 100:,.2f}".replace(",", " ")

    @property
    def total_stock(self):
        return sum(v.stock_qty for v in self.variants) if self.variants else 0

    @property
    def average_rating(self):
        if not self.reviews:
            return 0
        return round(sum(r.rating for r in self.reviews) / len(self.reviews), 1)

    @property
    def main_image(self):
        return self.images[0].url if self.images else "img/placeholder.svg"

    def __repr__(self):
        return f"<Product {self.name}>"


class ProductVariant(db.Model):
    """Конкретный вариант товара: цвет + размер, свой SKU и остаток."""
    __tablename__ = "product_variants"

    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey("products.id"), nullable=False)
    sku = db.Column(db.String(64), unique=True, nullable=False)
    color = db.Column(db.String(40), nullable=True)
    size = db.Column(db.String(20), nullable=True)
    price_override = db.Column(db.Integer, nullable=True)  # если отличается от base_price
    stock_qty = db.Column(db.Integer, nullable=False, default=0)

    @property
    def price(self):
        return self.price_override if self.price_override is not None else self.product.base_price

    @property
    def in_stock(self):
        return self.stock_qty > 0

    def __repr__(self):
        return f"<Variant {self.sku}>"


class ProductImage(db.Model):
    __tablename__ = "product_images"

    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey("products.id"), nullable=False)
    url = db.Column(db.String(255), nullable=False)
    alt = db.Column(db.String(150), nullable=True)
    sort_order = db.Column(db.Integer, default=0)


class Review(db.Model):
    __tablename__ = "reviews"

    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey("products.id"), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    rating = db.Column(db.Integer, nullable=False)  # 1..5
    text = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


# ---------------------------------------------------------------------------
# Корзина и избранное
# ---------------------------------------------------------------------------

class CartItem(db.Model):
    __tablename__ = "cart_items"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    variant_id = db.Column(db.Integer, db.ForeignKey("product_variants.id"), nullable=False)
    quantity = db.Column(db.Integer, nullable=False, default=1)
    added_at = db.Column(db.DateTime, default=datetime.utcnow)

    variant = db.relationship("ProductVariant")

    @property
    def line_total(self):
        return self.variant.price * self.quantity


class WishlistItem(db.Model):
    __tablename__ = "wishlist_items"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey("products.id"), nullable=False)
    added_at = db.Column(db.DateTime, default=datetime.utcnow)

    product = db.relationship("Product")


# ---------------------------------------------------------------------------
# Заказы и промокоды
# ---------------------------------------------------------------------------

ORDER_STATUSES = [
    "Создан",
    "Оплачен",
    "Собирается",
    "В пути",
    "Готов к выдаче",
    "Завершён",
    "Возврат",
]


class PromoCode(db.Model):
    __tablename__ = "promo_codes"

    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(40), unique=True, nullable=False)
    discount_percent = db.Column(db.Integer, nullable=False)
    active = db.Column(db.Boolean, default=True)
    valid_until = db.Column(db.DateTime, nullable=True)


class Order(db.Model):
    __tablename__ = "orders"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    status = db.Column(db.String(30), nullable=False, default=ORDER_STATUSES[0])

    # снимок адреса на момент заказа (чтобы изменение адреса не влияло на старые заказы)
    full_name = db.Column(db.String(120), nullable=False)
    phone = db.Column(db.String(30), nullable=False)
    city = db.Column(db.String(80), nullable=False)
    street = db.Column(db.String(160), nullable=False)

    promo_code = db.Column(db.String(40), nullable=True)
    discount_percent = db.Column(db.Integer, default=0)
    subtotal = db.Column(db.Integer, nullable=False, default=0)
    total = db.Column(db.Integer, nullable=False, default=0)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    items = db.relationship("OrderItem", backref="order", lazy=True, cascade="all, delete-orphan")

    @property
    def total_display(self):
        return f"{self.total / 100:,.2f}".replace(",", " ")


class OrderItem(db.Model):
    __tablename__ = "order_items"

    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey("orders.id"), nullable=False)
    variant_id = db.Column(db.Integer, db.ForeignKey("product_variants.id"), nullable=True)

    # снимок данных товара на момент покупки
    product_name = db.Column(db.String(150), nullable=False)
    variant_label = db.Column(db.String(80), nullable=True)  # напр. "Синий / M"
    unit_price = db.Column(db.Integer, nullable=False)
    quantity = db.Column(db.Integer, nullable=False, default=1)

    @property
    def line_total(self):
        return self.unit_price * self.quantity

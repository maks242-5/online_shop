"""
Скрипт для заполнения базы данных демонстрационными данными.

Запуск:
    python seed.py

Скрипт создаёт все таблицы (если их ещё нет), затем добавляет:
- админа и тестового покупателя,
- категории (Одежда, Обувь, Аксессуары + подкатегории),
- ~16 товаров с вариантами (цвет/размер) и остатками,
- один промокод.

Изображения товаров — плейсхолдеры с picsum.photos (генерируются по seed-слову,
поэтому для одного товара картинка всегда одна и та же). Замените ссылки
на реальные фото в админ-панели или прямо в этом скрипте.
"""
from app import create_app
from app.extensions import db
from app.models import (
    User, Category, Product, ProductVariant, ProductImage, PromoCode, Review
)

app = create_app()


def slugify(value):
    import re
    value = value.strip().lower()
    value = re.sub(r"[^\w]+", "-", value, flags=re.UNICODE)
    return value.strip("-_") or "item"


def image_for(seed_word, w=700, h=875):
    return f"https://picsum.photos/seed/{seed_word}/{w}/{h}"


CATALOG = [
    {
        "category": "Одежда",
        "children": ["Куртки", "Платья", "Футболки"],
        "products": [
            dict(name="Куртка Aero Shell", child="Куртки", brand="Nordwind", country="Украина",
                 price=3499, colors=["Чёрный", "Хаки"], sizes=["S", "M", "L", "XL"]),
            dict(name="Плащ Rain Line", child="Куртки", brand="Nordwind", country="Польша",
                 price=2890, colors=["Бежевый", "Чёрный"], sizes=["S", "M", "L"]),
            dict(name="Платье Linen Midi", child="Платья", brand="Studio Lyra", country="Италия",
                 price=1990, colors=["Молочный", "Терракот"], sizes=["XS", "S", "M"]),
            dict(name="Платье Silk Slip", child="Платья", brand="Studio Lyra", country="Франция",
                 price=2650, colors=["Чёрный", "Изумруд"], sizes=["XS", "S", "M", "L"]),
            dict(name="Футболка Basic Cotton", child="Футболки", brand="Everyday Co", country="Турция",
                 price=490, colors=["Белый", "Чёрный", "Серый"], sizes=["S", "M", "L", "XL"]),
            dict(name="Футболка Oversize Print", child="Футболки", brand="Everyday Co", country="Турция",
                 price=650, colors=["Белый", "Хаки"], sizes=["S", "M", "L"]),
        ],
    },
    {
        "category": "Обувь",
        "children": ["Кроссовки", "Ботинки", "Туфли"],
        "products": [
            dict(name="Кроссовки Trail Runner", child="Кроссовки", brand="Vector", country="Вьетнам",
                 price=2790, colors=["Чёрный", "Белый"], sizes=["38", "39", "40", "41", "42", "43"]),
            dict(name="Кроссовки Urban Knit", child="Кроссовки", brand="Vector", country="Вьетнам",
                 price=2350, colors=["Серый", "Синий"], sizes=["38", "39", "40", "41", "42"]),
            dict(name="Ботинки Chelsea Classic", child="Ботинки", brand="Northgate", country="Италия",
                 price=3990, colors=["Чёрный", "Коричневый"], sizes=["39", "40", "41", "42", "43", "44"]),
            dict(name="Ботинки Winter Trek", child="Ботинки", brand="Northgate", country="Украина",
                 price=3450, colors=["Чёрный"], sizes=["40", "41", "42", "43", "44"]),
            dict(name="Туфли Office Point", child="Туфли", brand="Maison Reve", country="Италия",
                 price=2990, colors=["Чёрный", "Бордовый"], sizes=["36", "37", "38", "39", "40"]),
        ],
    },
    {
        "category": "Аксессуары",
        "children": ["Сумки", "Ремни", "Головные уборы"],
        "products": [
            dict(name="Сумка Tote Canvas", child="Сумки", brand="Atelier Nord", country="Украина",
                 price=1290, colors=["Бежевый", "Чёрный"], sizes=None),
            dict(name="Сумка Crossbody Mini", child="Сумки", brand="Atelier Nord", country="Украина",
                 price=1590, colors=["Коричневый", "Чёрный"], sizes=None),
            dict(name="Ремень Leather Classic", child="Ремни", brand="Northgate", country="Италия",
                 price=790, colors=["Чёрный", "Коричневый"], sizes=["S/M", "L/XL"]),
            dict(name="Кепка Field Cap", child="Головные уборы", brand="Everyday Co", country="Турция",
                 price=450, colors=["Хаки", "Чёрный"], sizes=None),
            dict(name="Шапка Merino Beanie", child="Головные уборы", brand="Nordwind", country="Украина",
                 price=390, colors=["Серый", "Синий", "Чёрный"], sizes=None),
        ],
    },
]


def run():
    with app.app_context():
        db.create_all()

        if User.query.filter_by(email="admin@tema.shop").first() is None:
            admin = User(username="admin", email="admin@tema.shop", role="admin")
            admin.set_password("admin123")
            db.session.add(admin)

        if User.query.filter_by(email="demo@tema.shop").first() is None:
            demo = User(username="demo_user", email="demo@tema.shop", role="customer", age=27)
            demo.set_password("demo1234")
            db.session.add(demo)

        db.session.commit()

        if Category.query.count() > 0:
            print("База уже содержит категории — пропускаю сидирование каталога.")
        else:
            for block in CATALOG:
                parent = Category(name=block["category"], slug=slugify(block["category"]))
                db.session.add(parent)
                db.session.flush()

                child_map = {}
                for child_name in block["children"]:
                    child = Category(name=child_name, slug=slugify(f"{block['category']}-{child_name}"), parent_id=parent.id)
                    db.session.add(child)
                    db.session.flush()
                    child_map[child_name] = child

                for i, p in enumerate(block["products"]):
                    slug = slugify(p["name"]) + f"-{i}"
                    product = Product(
                        name=p["name"],
                        slug=slug,
                        description=(
                            f"{p['name']} от {p['brand']}. Качественные материалы, "
                            f"продуманный крой и универсальный стиль на каждый день."
                        ),
                        brand=p["brand"],
                        country=p["country"],
                        base_price=p["price"] * 100,
                        category_id=child_map[p["child"]].id,
                        is_featured=(i % 3 == 0),
                    )
                    db.session.add(product)
                    db.session.flush()

                    db.session.add(ProductImage(product_id=product.id, url=image_for(slug), sort_order=0))

                    colors = p["colors"] or [None]
                    sizes = p["sizes"] or [None]
                    counter = 1
                    for color in colors:
                        for size in sizes:
                            db.session.add(
                                ProductVariant(
                                    product_id=product.id,
                                    sku=f"{slug}-{counter}".upper(),
                                    color=color,
                                    size=size,
                                    stock_qty=(counter * 3) % 15 + 2,
                                )
                            )
                            counter += 1

            db.session.commit()
            print("Каталог создан: категории и товары добавлены.")

        if PromoCode.query.filter_by(code="WELCOME10").first() is None:
            db.session.add(PromoCode(code="WELCOME10", discount_percent=10, active=True))
            db.session.commit()
            print("Промокод WELCOME10 (−10%) создан.")

        print("\nГотово! Тестовые аккаунты:")
        print("  Админ:     admin@tema.shop / admin123")
        print("  Покупатель: demo@tema.shop / demo1234")


if __name__ == "__main__":
    run()

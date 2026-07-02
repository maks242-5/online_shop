from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user

from app.extensions import db
from app.models import CartItem, Order, OrderItem, Address, PromoCode
from datetime import datetime

orders_bp = Blueprint("orders", __name__, template_folder="../templates/orders")


@orders_bp.route("/checkout", methods=["GET", "POST"])
@login_required
def checkout():
    items = CartItem.query.filter_by(user_id=current_user.id).all()
    if not items:
        flash("Ваша корзина пуста.", "info")
        return redirect(url_for("catalog.product_list"))

    addresses = Address.query.filter_by(user_id=current_user.id).all()
    subtotal = sum(item.line_total for item in items)

    if request.method == "POST":
        address_id = request.form.get("address_id", type=int)
        address = Address.query.get(address_id) if address_id else None
        if not address or address.user_id != current_user.id:
            flash("Выберите адрес доставки.", "danger")
            return redirect(url_for("orders.checkout"))

        # out-of-stock проверка на всякий случай перед оформлением
        for item in items:
            if item.quantity > item.variant.stock_qty:
                flash(f"Недостаточно на складе: {item.variant.product.name}.", "danger")
                return redirect(url_for("cart.view_cart"))

        discount_percent = 0
        promo_input = request.form.get("promo_code", "").strip().upper()
        if promo_input:
            promo = PromoCode.query.filter_by(code=promo_input, active=True).first()
            if promo and (not promo.valid_until or promo.valid_until >= datetime.utcnow()):
                discount_percent = promo.discount_percent
            else:
                flash("Промокод недействителен.", "warning")

        total = round(subtotal * (100 - discount_percent) / 100)

        order = Order(
            user_id=current_user.id,
            full_name=address.full_name,
            phone=address.phone,
            city=address.city,
            street=address.street,
            promo_code=promo_input or None,
            discount_percent=discount_percent,
            subtotal=subtotal,
            total=total,
        )
        db.session.add(order)
        db.session.flush()  # получить order.id до commit

        for item in items:
            variant = item.variant
            label_parts = [p for p in [variant.color, variant.size] if p]
            db.session.add(
                OrderItem(
                    order_id=order.id,
                    variant_id=variant.id,
                    product_name=variant.product.name,
                    variant_label=" / ".join(label_parts) if label_parts else None,
                    unit_price=variant.price,
                    quantity=item.quantity,
                )
            )
            variant.stock_qty -= item.quantity
            db.session.delete(item)

        db.session.commit()
        flash("Заказ успешно оформлен!", "success")
        return redirect(url_for("orders.order_detail", order_id=order.id))

    return render_template(
        "orders/checkout.html", items=items, addresses=addresses, subtotal=subtotal
    )


@orders_bp.route("/history")
@login_required
def order_history():
    orders = (
        Order.query.filter_by(user_id=current_user.id)
        .order_by(Order.created_at.desc())
        .all()
    )
    return render_template("orders/order_history.html", orders=orders)


@orders_bp.route("/<int:order_id>")
@login_required
def order_detail(order_id):
    order = Order.query.get_or_404(order_id)
    if order.user_id != current_user.id and not current_user.is_admin:
        flash("Недостаточно прав.", "danger")
        return redirect(url_for("orders.order_history"))
    return render_template("orders/order_detail.html", order=order)

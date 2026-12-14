from datetime import date
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..models.address import Address
from ..models.catalog import Product
from ..models.orders import CartItem, Order, OrderItem
from ..models.user import User
from ..schemas.orders import (
    MAX_QUANTITY,
    AdminOrderView,
    CartItemView,
    CartView,
    CheckoutRequest,
    OrderAddress,
    OrderStatus,
    OrderView,
    PriceSummary,
)
from .age import validate_adult
from .pricing import active_discounts, discounted_price, utc_now


MAX_CART_LINES = 100
MAX_STOCK = 2_147_483_647
ZERO = Decimal("0.00")


class CommerceConflict(ValueError):
    pass


class CommerceNotFound(ValueError):
    pass


class InactiveAccount(ValueError):
    pass


class AdminPermissionRequired(ValueError):
    pass


def order_next_statuses(order: Order) -> list[OrderStatus]:
    if order.status == "pending":
        return ["preparing", "cancelled"]
    if order.status == "preparing":
        ready = "shipped" if order.delivery_method == "shipping" else "ready_for_pickup"
        return [ready, "cancelled"]
    if order.status in ("shipped", "ready_for_pickup"):
        return ["completed"]
    return []


def admin_view(order: Order) -> AdminOrderView:
    return AdminOrderView(
        **OrderView.model_validate(order).model_dump(),
        user_id=order.user_id,
        allowed_statuses=order_next_statuses(order),
    )


class CommerceService:
    def __init__(self, session: Session):
        self.session = session

    def cart(self, user_id: int) -> CartView:
        lines = self._cart_lines(user_id)
        products = self._products([line.product_id for line in lines])
        return self._cart_view(lines, products)

    def update_cart(self, user_id: int, product_id: int, quantity: int | None, *, add: bool = False) -> CartView:
        self._lock_customer(user_id)
        lines = self._cart_lines(user_id)
        line = next((item for item in lines if item.product_id == product_id), None)
        if quantity is None:
            if line is not None:
                self.session.delete(line)
        else:
            product = self._products([product_id], lock=True).get(product_id)
            if product is None or not product.is_active:
                raise CommerceNotFound("El producto no está disponible.")
            if add and line is not None:
                quantity += line.quantity
            if quantity > min(product.stock, MAX_QUANTITY):
                raise CommerceConflict(f"No hay stock suficiente para {product.name} o superaste el límite por producto.")
            if line is None:
                if len(lines) >= MAX_CART_LINES:
                    raise CommerceConflict("El carrito alcanzó el límite de productos distintos.")
                self.session.add(CartItem(user_id=user_id, product_id=product_id, quantity=quantity))
            else:
                line.quantity = quantity
        result = self.cart(user_id)
        self.session.commit()
        return result

    def checkout(self, user_id: int, data: CheckoutRequest) -> OrderView:
        customer = self._lock_customer(user_id)
        key = str(data.idempotency_key)
        existing = self.session.scalar(
            select(Order).where(Order.user_id == user_id, Order.idempotency_key == key)
        )
        if existing is not None:
            if (existing.delivery_method, existing.address_id, existing.payment_method) != (
                data.delivery_method, data.address_id, data.payment_method,
            ):
                raise CommerceConflict("La referencia ya se usó con otros datos del pedido.")
            result = OrderView.model_validate(existing)
            self.session.commit()
            return result

        validate_adult(customer.birth_date, date.today())
        lines = self._cart_lines(user_id)
        if not lines:
            raise CommerceConflict("El carrito está vacío.")
        address = self._delivery_address(user_id, data.address_id)
        products = self._products([line.product_id for line in lines], lock=True)
        now = utc_now()
        discounts = active_discounts(self.session, products, at=now)
        items = self._price_items(lines, products, discounts)
        for item in items:
            if not item.available:
                raise CommerceConflict(f"Revisá la disponibilidad de {item.product_name}.")

        totals = self._totals(items)
        order = Order(
            user_id=user_id, idempotency_key=key, delivery_method=data.delivery_method,
            address_id=data.address_id, delivery_address=address, payment_method=data.payment_method,
            created_at=now.replace(microsecond=0), **totals.model_dump(),
        )
        for line, item in zip(lines, items, strict=True):
            order.items.append(OrderItem(**item.model_dump(exclude={"available", "stock"})))
            products[line.product_id].stock -= line.quantity
            self.session.delete(line)
        self.session.add(order)
        self.session.flush()
        result = OrderView.model_validate(order)
        self.session.commit()
        return result

    def orders(self, user_id: int | None, offset: int, limit: int) -> list[Order]:
        query = select(Order).order_by(Order.id.desc()).offset(offset).limit(limit)
        if user_id is not None:
            query = query.where(Order.user_id == user_id)
        return list(self.session.scalars(query))

    def order(self, order_id: int, user_id: int | None = None, *, lock: bool = False) -> Order:
        query = select(Order).where(Order.id == order_id)
        if user_id is not None:
            query = query.where(Order.user_id == user_id)
        order = self.session.scalar(query.with_for_update() if lock else query)
        if order is None:
            raise CommerceNotFound("Pedido no encontrado.")
        return order

    def update_status(self, admin_id: int, order_id: int, status: OrderStatus) -> AdminOrderView:
        admin = self._lock_customer(admin_id)
        if not admin.is_admin:
            raise AdminPermissionRequired("Esta operación requiere una cuenta administradora.")
        order = self.order(order_id, lock=True)
        if status not in order_next_statuses(order):
            raise CommerceConflict("Ese cambio de estado no está permitido.")
        if status == "cancelled":
            products = self._products([item.product_id for item in order.items], lock=True)
            if any(products[item.product_id].stock > MAX_STOCK - item.quantity for item in order.items):
                raise CommerceConflict("Ajustá el stock antes de cancelar. La reposición supera el límite de inventario.")
            for item in order.items:
                products[item.product_id].stock += item.quantity
        order.status = status
        result = admin_view(order)
        self.session.commit()
        return result

    def _begin_write(self) -> None:
        # Authentication opened a read transaction. Use a fresh MySQL transaction
        # with current pricing reads while avoiding gap locks on missing rows.
        self.session.rollback()
        if self.session.get_bind().dialect.name in ("mysql", "mariadb"):
            self.session.connection(execution_options={"isolation_level": "READ COMMITTED"})

    def _lock_customer(self, user_id: int) -> User:
        self._begin_write()
        user = self.session.scalar(select(User).where(User.id == user_id).with_for_update())
        if user is None or not user.is_active:
            raise InactiveAccount("La cuenta está inactiva.")
        return user

    def _cart_lines(self, user_id: int) -> list[CartItem]:
        # All cart writes are serialized by the lock on the owning user.
        query = select(CartItem).where(CartItem.user_id == user_id).order_by(CartItem.product_id)
        return list(self.session.scalars(query))

    def _products(self, ids: list[int], *, lock: bool = False) -> dict[int, Product]:
        if not ids:
            return {}
        query = select(Product).where(Product.id.in_(ids)).order_by(Product.id)
        return {product.id: product for product in self.session.scalars(query.with_for_update() if lock else query)}

    def _delivery_address(self, user_id: int, address_id: int | None) -> dict | None:
        if address_id is None:
            return None
        address = self.session.scalar(
            select(Address).where(
                Address.id == address_id, Address.user_id == user_id, Address.deleted_at.is_(None),
            ).with_for_update()
        )
        if address is None:
            raise CommerceNotFound("Dirección no encontrada.")
        return {field: getattr(address, field) for field in OrderAddress.model_fields}

    def _cart_view(self, lines: list[CartItem], products: dict[int, Product]) -> CartView:
        items = self._price_items(lines, products, active_discounts(self.session, products))
        return CartView(items=items, can_checkout=bool(items) and all(item.available for item in items),
                        **self._totals(items).model_dump())

    @staticmethod
    def _price_items(
        lines: list[CartItem], products: dict[int, Product], discounts: dict[int, int],
    ) -> list[CartItemView]:
        result = []
        for line in lines:
            product = products[line.product_id]
            discount = discounts.get(product.id, 0)
            result.append(CartItemView(
                product_id=product.id, product_name=product.name, quantity=line.quantity,
                unit_price=product.price, final_unit_price=discounted_price(product.price, discount),
                discount_percent=discount, available=product.is_active and product.stock >= line.quantity,
                stock=product.stock,
            ))
        return result

    @staticmethod
    def _totals(items: list[CartItemView]) -> PriceSummary:
        subtotal = sum((item.unit_price * item.quantity for item in items), ZERO)
        total = sum((item.final_unit_price * item.quantity for item in items), ZERO)
        return PriceSummary(subtotal=subtotal, discount=subtotal - total, total=total)

from datetime import datetime, timezone,timedelta
from decimal import Decimal
import uuid
from dataclasses import dataclass, field
from app.core.exceptions.exception import AppException,OutOfStock
from app.domain.interfaces.address_interface import IAddressRepository
from app.domain.interfaces.cart_interface import ICartRepository
from app.domain.interfaces.order_interface import IOrderRepository
from app.domain.interfaces.payment.provider import IPaymentProvider
from app.domain.repositories.payment_repo import PaymentRepository
from app.domain.repositories.business_repo import BusinessRepository
from app.domain.repositories.product_repo import ProductRepository
from app.presentation.schemas.orders import CreateOrderSchema,BuyNowSchema
from app.presentation.schemas.type import PaymentType,OrderStatus,PaymentStatus
from app.infrastructure.models import Payments,Orders

DEFAULT_DELIVERY_DAYS = 21
@dataclass
class StockResult:
    fulfilled: list = field(default_factory=list)
    unavailable: list = field(default_factory=list)



class PaymentService:

    def __init__(self,
                 payment_repo:PaymentRepository,
                 cart_repo:ICartRepository,
                 address_repo:IAddressRepository,
                 order_repo:IOrderRepository,
                 product_repo: ProductRepository,
                 businessvehiclerepo:BusinessRepository,
                 payment_provider:IPaymentProvider
                 ):
        
        self.paymentrepo = payment_repo
        self.cartrepo = cart_repo
        self.productrepo = product_repo
        self.addressrepo = address_repo
        self.orderrepo = order_repo
        self.businessvehiclerepo=businessvehiclerepo
        self.payment_provider = payment_provider
        self.session = self.paymentrepo.session




    async def _deduct_order_stock(self, order) -> StockResult:
        """Takes stock item by item. Items that are no longer in stock are reported, not fatal."""
        result = StockResult()

        # a fixed order (by product) stops two orders from locking the same rows in opposite order
        items = sorted(order.order_items, key=lambda i: str(i.product_id))

        for item in items:
            if item.product_id is None:
                # not a product line (for example a vehicle): nothing to deduct
                result.fulfilled.append(item)
                continue

            if await self.productrepo.deduct_stock(item.product_id, item.quantity):
                item.status = "confirmed"
                result.fulfilled.append(item)
            else:
                item.status = "unavailable"
                result.unavailable.append(item)

        return result

    async def _setup_provider_payment(self,payment:Payments,order: Orders):   
        try:
            payment_response = (
                await self.payment_provider.initialize_payment(
                    email=payment.email,
                    amount=payment.amount,
                    reference=payment.reference,
                )
            )
    
        except Exception as exc:
            # Payment exists but provider initialization failed.
            # Mark the payment/order appropriately.
            await self.paymentrepo.update_payment_status(
                payment.id,
                status=PaymentStatus.FAILED,

            )

            await self.orderrepo.update_order_status(
                order.id,
                status=OrderStatus.FAILED
            )
            await self.session.commit()

            raise AppException(
                status_code=502,
                error_code="PAYMENT_INITIALIZATION_FAILED",
                message="Unable to initialize payment",
            ) from exc
        
        await self.paymentrepo.update_payment_status(
                payment_id=payment.id,
                status=PaymentStatus.PENDING,
                provider_transaction_id=payment_response.get("reference")
        )

        return payment_response 



    async def initialize_checkout(
        self,
        user_id: uuid.UUID,
        customer_email: str,
        data: CreateOrderSchema,
    ):
        try:
            cart = await self.cartrepo.findCartByUserId(user_id)

            if not cart or not cart.cart_items:
                raise AppException(
                    status_code=400,
                    error_code="CART_EMPTY",
                    message="Your cart is empty",
                )

            # Work out the total
            amount = Decimal("0")
            for item in cart.cart_items:
                if not item.product.in_stock or item.product.quantity <= 0:
                    raise AppException(
                        status_code=400,
                        error_code="INVALID_QUANTITY",
                        message="Invalid quantity",
                    )
                is_product = item.item_type == "product" and item.product_id
                is_vehicle = item.item_type == "vehicle" and item.vehicle_id
                if not (is_product or is_vehicle):
                    raise AppException(
                        status_code=400,
                        error_code="INVALID_ITEM",
                        message="Invalid item in cart",
                    )
                amount += item.subtotal

            if amount <= 0:
                raise AppException(
                    status_code=400,
                    error_code="INVALID_TOTAL",
                    message="Order total must be greater than zero",
                )

            # Check the address before writing anything
            if data.address is None:
                if data.address_id is None:
                    raise AppException(
                        status_code=400,
                        error_code="ADDRESS_REQUIRED",
                        message="Address is required",
                    )
                address = await self.addressrepo.get_user_address(
                    address_id=data.address_id,
                    user_id=user_id,
                )
                if address is None:
                    raise AppException(
                        status_code=404,
                        error_code="ADDRESS_NOT_FOUND",
                        message="Address not found",
                    )
                address_id = data.address_id
            else:
                address_id = await self.addressrepo.create_address(
                    user_id=user_id,
                    data=data.address,
                )

            now = datetime.now(timezone.utc)

            reference = f"pay-{now.strftime('%Y-%m-%d')}-{uuid.uuid4().hex[:15].lower()}"

            # All writes run in the transaction that is already open
            delivery_date = now + timedelta(days=DEFAULT_DELIVERY_DAYS)
            payment = await self.paymentrepo.create(
                user_id=user_id,
                email=customer_email,
                reference=reference,
                amount=amount,
                provider=PaymentType.PAYSTACK,
                payment_type=data.payment_type,
                delivery_date=delivery_date,
                shipping_method=data.shipping_method,
            )

            readable_order_id = f"ord-{now.strftime('%Y-%m-%d')}-{uuid.uuid4().hex[:15].lower()}"

            order = await self.orderrepo.create_order(
                user_id=user_id,
                address_id=address_id,
                payment_id=payment.id,
                amount=amount,
                order_id=readable_order_id,
                payment_method=data.payment_type,
                delivery_date=delivery_date,
                shipping_method=data.shipping_method,
            )

            await self.orderrepo.create_order_items(
                order_id=order.id,
                cart_items=cart.cart_items,   # was cart.cartitems
            )


            await self.session.commit()

        except Exception:
            await self.session.rollback()
            raise

        # Reload after commit, then call Paystack outside the transaction
        await self.session.refresh(payment)
        await self.session.refresh(order)
        return await self._setup_provider_payment(payment, order)




    async def confirm_payment(self, reference: str):
        payment = await self.paymentrepo.get_by_reference(reference)

        if payment is None:
            raise AppException(
                status_code=404,
                error_code="PAYMENT_NOT_FOUND",
                message="Payment not found",
            )
        

        # Already processed (webhook and frontend verify can both arrive)
        if payment.status == PaymentStatus.PAID:
                return {"status": "already_processed", "payment_id": payment.id}
        

        # Failed, cancelled etc.: report it, nothing more to do
        if payment.status != PaymentStatus.PENDING:
            return {"status": getattr(payment.status, "value", str(payment.status)), "payment_id": payment.id}

        tx = await self.payment_provider.verify_payment(reference=reference)

        print(f"Payment verification response: {tx}")

        if tx.get("reference") != payment.provider_transaction_id:
            raise AppException(
                status_code=400,
                error_code="PAYMENT_REFERENCE_MISMATCH",
                message="Payment reference mismatch",
            )
        
        
        print(payment.currency, tx.get("currency"), payment.amount, tx.get("amount"))

        if tx.get("currency") != payment.currency:
            raise AppException(
                status_code=400,
                error_code="PAYMENT_CURRENCY_MISMATCH",
                message="Payment currency mismatch",
            )
        expected_amount = Decimal(str(payment.amount)).quantize(Decimal("0.01"))
        if tx.get("amount") != expected_amount:
            raise AppException(
                status_code=400,
                error_code="PAYMENT_AMOUNT_MISMATCH",
                message="Payment amount mismatch",
            )

         
        if  tx.get("status") != "success":
            return {"status": tx.get("status"), "payment_id": payment.id}

        try:
            # Re-fetch with a row lock so two requests cannot confirm the same payment
            payment = await self.paymentrepo.get_by_reference(reference, for_update=True)

            if payment is None:
                raise AppException(
                    status_code=404,
                    error_code="PAYMENT_NOT_FOUND",
                    message="Payment not found",
                )

            if payment.status == PaymentStatus.PAID:
                await self.session.rollback()  # release the lock
                return {"status": "already_processed", "payment_id": payment.id}

            order = await self.orderrepo.get_order_by_payment_id(payment.id)
            if order is None:
                raise AppException(
                    status_code=404,
                    error_code="ORDER_NOT_FOUND",
                    message="Order not found",
                )
            

            payment.status = PaymentStatus.PAID
            payment.provider_transaction_id = str(tx["id"])

            stock = await self._deduct_order_stock(order)

            if not stock.unavailable:
                order.status = OrderStatus.CONFIRMED.value
                outcome = "success"

            elif stock.fulfilled:
                order.status = OrderStatus.PARTIALLY_CONFIRMED.value
                order.refund_amount = sum((i.subtotal for i in stock.unavailable), Decimal("0"))
                outcome = "partial"

            else:
                order.status = OrderStatus.REFUND_REQUIRED.value
                order.refund_amount = order.amount
                outcome = "refund_required"

            # only a cart checkout empties the cart; "buy now" must leave it alone
            if outcome != "refund_required" and order.source == "cart":
                cart = await self.cartrepo.findCartByUserId(payment.user_id)
                if cart:
                    await self.cartrepo.clear_cart_items(cart.id)

            payment_id, order_id = payment.id, order.id
            await self.session.commit()
            print(f"Payment Succeeded: payment_id={payment_id}, order_id={order_id}")

        except Exception:
            await self.session.rollback()
            raise

        return {"status": "success", "payment_id": payment_id, "order_id": order_id}


    async def initialize_buy_now(self, user_id: uuid.UUID, customer_email: str, data: BuyNowSchema):
        # the item, priced from the database ----
        try:
            if data.item_type != "product":
                raise AppException(status_code=400, error_code="INVALID_ITEM", message="Only products can be bought right now")

            product = await self.productrepo.findById(identifier=data.item_id)
            if product is None:
                raise AppException(status_code=404, error_code="ITEM_NOT_FOUND", message="Product not found")

            if not product.in_stock or product.quantity <= 0:
                raise AppException(status_code=400, error_code="OUT_OF_STOCK", message="This product is out of stock")

            if data.quantity > product.quantity:
                raise AppException(
                    status_code=400,
                    error_code="INSUFFICIENT_STOCK",
                    message=f"Only {product.quantity} left in stock",
                )

            amount = Decimal(product.price) * data.quantity
            if amount <= 0:
                raise AppException(status_code=400, error_code="INVALID_TOTAL", message="Order total must be greater than zero")

            # ---- 2. the address, checked before anything is written ----
            if data.address is None:
                address = await self.addressrepo.get_user_address(address_id=address_id, user_id=user_id)
                if address is None:
                    raise AppException(status_code=404, error_code="ADDRESS_NOT_FOUND", message="Address not found")
                address_id = data.address_id
            else:
                address_id = await self.addressrepo.create_address(user_id=user_id, data=data.address)

            # ---- 3. payment and order records ----
            now = datetime.now(timezone.utc)
            stamp = now.strftime("%Y-%m-%d")
            reference = f"pay-{stamp}-{uuid.uuid4().hex[:10].lower()}"
            delivery_date = data.delivery_date or (now + timedelta(days=DEFAULT_DELIVERY_DAYS))

            payment = await self.paymentrepo.create(
                user_id=user_id,
                email=customer_email,
                reference=reference,
                amount=amount,
                provider=PaymentType.PAYSTACK,
                payment_type=data.payment_method,
                delivery_date=delivery_date,
                shipping_method=data.shipping_method,
            )

            order = await self.orderrepo.create_order(
                user_id=user_id,
                address_id=address_id,
                payment_id=payment.id,
                amount=amount,
                order_id=f"ord-{stamp}-{uuid.uuid4().hex[:10].lower()}",
                payment_method=data.payment_method,
                delivery_date=delivery_date,
                shipping_method=data.shipping_method,
                source="buy_now"
            )

            # one item built from the product (there is no cart here); match these names to your OrderItem model
            await self.orderrepo.create_order_items(
                order_id=order.id,
                product=product,
                quantity=data.quantity,
                colour=data.colour
            )

            await self.session.commit()

        except Exception:
            await self.session.rollback()
            raise

        await self.session.refresh(payment)
        await self.session.refresh(order)
        return await self._setup_provider_payment(payment, order)

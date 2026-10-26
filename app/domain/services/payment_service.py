from datetime import date
from decimal import Decimal
import uuid
from app.core.exceptions.exception import AppException
from app.domain.interfaces.address_interface import IAddressRepository
from app.domain.interfaces.cart_interface import ICartRepository
from app.domain.interfaces.order_interface import IOrderRepository
from app.domain.interfaces.payment.provider import IPaymentProvider
from app.domain.repositories.payment_repo import PaymentRepository
from app.presentation.schemas.orders import CreateOrderSchema
from app.presentation.schemas.type import PaymentType,OrderStatus,PaymentStatus


class PaymentService:

    def __init__(self,payment_repo:PaymentRepository,
                 cart_repo:ICartRepository,
                 address_repo:IAddressRepository,
                 order_repo:IOrderRepository,
                 payment_provider:IPaymentProvider
                 ):
        
        self.paymentrepo = payment_repo
        self.cartrepo = cart_repo
        self.addressrepo = address_repo
        self.orderrepo = order_repo
        self.session = self.paymentrepo.session
        self.payment_provider : payment_provider

    async def initialize_checkout(self,user_id: uuid.UUID,customer_email:str,data: CreateOrderSchema,):
        cart = await self.cartrepo.findCartByUserId(user_id)

        if not cart or not cart.cart_items:
            raise AppException(
                status_code=400,
                error_code="CART_EMPTY",
                message="Your cart is empty",
            )
        amount = Decimal("0")

        for item in cart.cart_items:

            if item.quantity <= 0:
                raise AppException(
                    status_code=400,
                    error_code="INVALID_QUANTITY",
                    message="Invalid quantity",
                )
            if (item.item_type == "product" and item.product_id):        
                amount += item.subtotal
            elif (item.item_type == "vehicle" and item.vehicle_id):               
                amount += item.subtotal
            else:
                raise AppException(
                    status_code=400,
                    error_code="INVALID_ITEM",
                    message="Invalid item in cart",
                )
            
            if amount <= 0:
                raise AppException(
                    status_code=400,
                    error_code="INVALID_TOTAL",
                    message="Order total must be greater than zero",
                )
        

        address_id = data.address_id

        if data.address is not None:

            address_id = await self.addressrepo.create_address(
                user_id=user_id,
                data=data.address,
            )

        if address_id is None:
            raise AppException(
                status_code=400,
                error_code="ADDRESS_REQUIRED",
                message="Address is required",
            )
        
        if data.address is None:

            address = await self.addressrepo.get_user_address(
                address_id=address_id,
                user_id=user_id,
            )

            if address is None:
                raise AppException(
                    status_code=404,
                    error_code="ADDRESS_NOT_FOUND",
                    message="Address not found",
                )
         # Create payment reference
        reference = f"PAY-{date.today().strftime('%Y-%m-%d')}-{uuid.uuid4().hex[:20].upper()}"

        async with self.session.begin():
            payment = await self.paymentrepo.create(
                user_id=user_id,
                email=customer_email,
                reference=reference,
                amount=amount,
                provider="paystack",
                payment_type=data.payment_type,
                delivery_date=data.delivery_date,
                address_id=address_id,
                shipping_method=data.shipping_method,
            )

            order = await self.orderrepo.create_order(
                data=data,
                user_id=user_id,
                address_id=address_id,
                payment_id=payment.id,
                amount=amount,
                status = OrderStatus.PAYMENT_PENDING,
            )
            
            await self.orderrepo.create_order_items(
                order_id=order.id,
                cart_items=cart.cartitems,
                )
        return await self._setup_payment(payment,order)
    
    async def _setup_payment(self,payment,order):   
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
                status=OrderStatus.FAILED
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

        return payment_response 


    async def process_successful_payment(
        self,
        transaction: dict,
    ):

        reference = transaction["reference"]

        async with self.session.begin():

            payment = await self.paymentrepo.get_by_reference(
                reference
            )

            if payment is None:
                raise AppException(
                    status_code=404,
                    error_code="PAYMENT_NOT_FOUND",
                    message="Payment not found",
                )

            # Idempotency
            if payment.status == PaymentStatus.PAID:
                return
            
            if payment.status != PaymentStatus.PENDING:
                return
            
            if payment.provider == PaymentType.PAYSTACK:
                # Paystack amounts are in kobo
                paid_amount = (
                    Decimal(str(transaction["amount"]))
                    / Decimal("100")
                )
            else:
                Decimal(str(transaction["amount"]))

            if paid_amount != payment.amount:
                raise AppException(
                    status_code=400,
                    error_code="PAYMENT_AMOUNT_MISMATCH",
                    message="Payment amount mismatch",
                )

            if transaction["currency"] != payment.currency:
                raise AppException(
                    status_code=400,
                    error_code="PAYMENT_CURRENCY_MISMATCH",
                    message="Currency mismatch",
                )

            if transaction["status"] != "success":
                return

            payment.status = PaymentStatus.PAID

            payment.provider_transaction_id = str(
                transaction["id"]
            )

            order = await self.orderrepo.get_by_payment_id(
                payment.id
            )

            if order is None:
                raise AppException(
                    status_code=404,
                    error_code="ORDER_NOT_FOUND",
                    message="Order not found",
                )

            order.status = OrderStatus.CONFIRMED
            return


    async def verify_payment(
        self,
        reference: str,
    ):
        payment = await self.paymentrepo.get_by_reference(
            reference
        )

        if payment is None:
            raise AppException(
                status_code=404,
                error_code="PAYMENT_NOT_FOUND",
                message="Payment not found",
            )

        # If already processed, don't process it again.
        if payment.status == PaymentStatus.PAID:
            return {
                "status": "already_processed",
                "payment_id": payment.id,
            }

        transaction_data = await self.payment_provider.verify_payment(
            reference=reference
        )
        # Verify the reference
        if transaction_data.get("reference") != payment.reference:
            raise AppException(
                status_code=400,
                error_code="PAYMENT_REFERENCE_MISMATCH",
                message="Payment reference mismatch",
            )

        # Verify currency
        if transaction_data.get("currency") != payment.currency:
            raise AppException(
                status_code=400,
                error_code="PAYMENT_CURRENCY_MISMATCH",
                message="Payment currency mismatch",
            )

        # Verify amount
        paid_amount = (
            Decimal(str(transaction_data["amount"]))
            / Decimal("100")
        )

        if paid_amount != payment.amount:
            raise AppException(
                status_code=400,
                error_code="PAYMENT_AMOUNT_MISMATCH",
                message="Payment amount mismatch",
            )

        transaction_status = transaction_data.get("status")

        # Payment not successful
        if transaction_status != "success":
            return {
                "status": transaction_status,
                "payment_id": payment.id,
            }

        # Mark application payment as PAID
        async with self.session.begin():

            # Re-fetch with row lock inside transaction
            payment = await self.paymentrepo.get_by_reference(
                reference
            )

            if payment is None:
                raise AppException(
                    status_code=404,
                    error_code="PAYMENT_NOT_FOUND",
                    message="Payment not found",
                )

            # Idempotency
            if payment.status == PaymentStatus.PAID:
                return {
                    "status": "already_processed",
                    "payment_id": payment.id,
                }

            payment.status = PaymentStatus.PAID

            payment.provider_transaction_id = str(
                transaction_data["id"]
            )

            order = await self.orderrepo.get_by_payment_id(
                payment.id
            )

            if order is None:
                raise AppException(
                    status_code=404,
                    error_code="ORDER_NOT_FOUND",
                    message="Order not found",
                )

            order.status = OrderStatus.CONFIRMED

        return {
            "status": "success",
            "payment_id": payment.id,
            "order_id": order.id,
        }   
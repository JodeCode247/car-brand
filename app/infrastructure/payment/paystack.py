from app.domain.interfaces.payment.provider import IPaymentProvider
import httpx
from decimal import Decimal
from app.presentation.schemas.type import PaymentStatus,OrderStatus
from app.core.config import settings
from app.core.exceptions.exception import AppException

class PaystackProvider(IPaymentProvider):

    BASE_URL = "https://api.paystack.co"

    def __init__(self):
        self.secret_key = settings.PAYSTACK_SECRET_KEY

    def _headers(self) -> dict[str, str]:
        return {
            "Authorization": f"Bearer {self.secret_key}",
            "Content-Type": "application/json",
        }

    @staticmethod
    def _to_kobo(amount: Decimal) -> int:
        return int(amount * Decimal("100"))
    
    async def initialize_payment(
            self,
            email:str,
            amount:Decimal,
            reference:str,
            callback_url: str | None = None) -> dict:
        
        payload = {
            "email": email,
            "amount": str(self._to_kobo(amount)),
            "currency": "NGN",
            "reference": reference,
        }

        if callback_url:
            payload["callback_url"] = callback_url

        try:
            async with httpx.AsyncClient(
                base_url=self.BASE_URL,
                timeout=15.0,
            ) as client:

                response = await client.post(
                    "/transaction/initialize",
                    headers=self._headers(),
                    json=payload,
                )
        except httpx.RequestError as exc:
            raise AppException(
                status_code=502,
                error_code="PAYSTACK_UNAVAILABLE",
                message="Unable to connect to Paystack",
            ) from exc

        res = response.json()

        if not response.is_success or not res.get("status"):
            raise AppException(
                status_code=502,
                error_code="PAYSTACK_INITIALIZATION_FAILED",
                message=data.get(
                    "message",
                    "Unable to initialize payment",
                ),
            )
        
        data = res["data"]

        return {
            "authorization_url": data.get("authorization_url"),
            "access_code": data.get("access_code"),
            "reference": data.get("reference")
        }

    async def verify_payment(
        self,
        reference: str,
    ) -> dict:

        try:
            async with httpx.AsyncClient(
                base_url=self.BASE_URL,
                timeout=15.0,
            ) as client:

                response = await client.get(
                    f"/transaction/verify/{reference}",
                    headers=self._headers(),
                )
        except httpx.RequestError as exc:
            raise AppException(
                status_code=502,
                error_code="PAYSTACK_UNAVAILABLE",
                message="Unable to connect to Paystack",
            ) from exc

        data = response.json()

        if not response.is_success or not data.get("status"):
            raise AppException(
                status_code=502,
                error_code="PAYSTACK_VERIFICATION_FAILED",
                message=data.get(
                    "message",
                    "Unable to verify payment",
                ),
            )

        paystack_response = data["data"]
        amount_in_kobo = paystack_response.get("amount", 0)
        amount_in_naira = (Decimal(str(amount_in_kobo)) / Decimal("100")).quantize(Decimal("0.01"))

        return {
            "id":paystack_response.get("id"),
            "reference":paystack_response.get("reference"),
            "currency":paystack_response["currency"],
            "amount": amount_in_naira,
            "status": paystack_response.get("status"),
        }


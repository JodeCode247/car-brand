from app.infrastructure.factory.payment_factory import get_payment_provider,PaymentService,PaymentFactory
from app.domain.interfaces.payment.provider import IPaymentProvider
from uuid import UUID
import hashlib
import hmac
import json
from fastapi import APIRouter, Request, Response, status,Depends
from app.core.config import settings
from app.presentation.schemas.type import PaymentType


router = APIRouter(tags=["Webhooks"])


@router.post("/payments/webhook/paystack")
async def paystack_webhook(
    request: Request,
    payment_provider: IPaymentProvider = Depends(get_payment_provider(PaymentType.PAYSTACK)),
    service:PaymentService = Depends(PaymentFactory)

):
    payload = await request.body()

    signature = request.headers.get(
        "x-paystack-signature"
    )

    if not signature:
        return Response(
            status_code=status.HTTP_401_UNAUTHORIZED
        )

    expected_signature = hmac.new(
        settings.PAYSTACK_SECRET_KEY.encode(),
        payload,
        hashlib.sha512,
    ).hexdigest()

    if not hmac.compare_digest(
        expected_signature,
        signature,
    ):
        return Response(
            status_code=status.HTTP_401_UNAUTHORIZED
        )

    event = json.loads(payload)

    if event.get("event") != "charge.success":
        return Response(status_code=200)
    
    reference = event["data"]["reference"]

    await service.verify_payment(refrence=reference)

    return Response(
        status_code=status.HTTP_200_OK
    )
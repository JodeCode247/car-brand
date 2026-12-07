from app.infrastructure.factory.payment_factory import PaymentService,PaymentFactory
import hashlib
import hmac
import json
from fastapi import APIRouter, Request, Response, status,Depends
from app.core.config import settings
from app.core.exceptions.exception import AppException
import logging
logger = logging.getLogger(__name__)

router = APIRouter(tags=["Webhooks"])


@router.post("/webhook/paystack")
async def paystack_webhook(
    request: Request,
    service: PaymentService = Depends(PaymentFactory),
):
    payload = await request.body()
    signature = request.headers.get("x-paystack-signature")

    if not signature:
        return Response(status_code=status.HTTP_401_UNAUTHORIZED)

    expected_signature = hmac.new(
        settings.PAYSTACK_SECRET_KEY.encode(),
        payload,
        hashlib.sha512,
    ).hexdigest()

    if not hmac.compare_digest(expected_signature, signature):
        return Response(status_code=status.HTTP_401_UNAUTHORIZED)


    try:
        event = json.loads(payload)
        if event.get("event") != "charge.success":
            return Response(status_code=status.HTTP_200_OK)
        reference = event["data"]["reference"]
    except (ValueError, KeyError, TypeError):
        return Response(status_code=status.HTTP_400_BAD_REQUEST)

    try:
        await service.confirm_payment(reference=reference)
    except AppException as exc:
        # Permanent problems (unknown reference, mismatch): retrying will not help.
        # Acknowledge so Paystack stops retrying, and log for investigation.
        logger.error("Paystack webhook rejected: ref=%s error=%s", reference, exc)
        return Response(status_code=status.HTTP_200_OK)
    # Any other exception (database down etc.) becomes a 500, so Paystack retries later.

    return Response(status_code=status.HTTP_200_OK)

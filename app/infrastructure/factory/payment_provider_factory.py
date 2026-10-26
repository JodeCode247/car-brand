from app.presentation.schemas.type import PaymentType
from app.domain.interfaces.payment.provider import IPaymentProvider
from app.infrastructure.payment.paystack import PaystackProvider


def get_payment_provider(
    provider: PaymentType,
) -> IPaymentProvider:

    processors = {
        PaymentType.PAYSTACK: PaystackProvider,
    }

    provider_class = processors.get(provider)

    if provider_class is None:
        raise ValueError(
            f"Unsupported payment method: {provider}"
        )

    return provider_class
from app.presentation.schemas.type import PaymentProvider
from app.domain.interfaces.payment.provider import IPaymentProvider
from app.infrastructure.payment.paystack import PaystackProvider


def get_payment_provider(
    provider: PaymentProvider,
) -> IPaymentProvider:

    processors = {
        PaymentProvider.PAYSTACK: PaystackProvider,
    }

    provider_class = processors.get(provider)

    if provider_class is None:
        raise ValueError(
            f"Unsupported payment method: {provider}"
        )

    return provider_class()
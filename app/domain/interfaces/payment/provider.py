from abc import ABC, abstractmethod
from decimal import Decimal


class IPaymentProvider(ABC):

    @abstractmethod
    async def initialize_payment(
        self,
        *,
        email: str,
        amount: Decimal,
        reference: str,
        callback_url: str | None = None,
    ) -> dict:
        raise NotImplementedError

    @abstractmethod
    async def verify_payment(
        self,
        *,
        reference: str,
    ) -> dict:
        raise NotImplementedError
    
    # @abstractmethod
    # async def handle_webhook(self,*args,**kwargs):
    #     pass

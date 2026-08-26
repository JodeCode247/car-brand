import asyncio
from app.infrastructure.messaging.message_broker import MessageBroker
from app.infrastructure.messaging.consumers.email_consumer import send_otp_email_handler
from app.core.config import settings

broker = MessageBroker(settings.BROKER)

async def main():
    await broker.start()
    await broker.consume(
        topic="send_otp_email",
        handler=send_otp_email_handler
    )

asyncio.run(main())
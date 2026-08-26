from email.message import EmailMessage
import aiosmtplib
from app.core.config import settings


class EmailService():
    async def send(
            to_email: str,
            subject:str,
            body:str):
        message = EmailMessage()

        message['From'] = settings.MAIL_FROM
        message['To'] = to_email
        message['Subject'] = subject

        message.set_content(body)

        response = await aiosmtplib.send(
            message,
            hostname=settings.MAIL_SERVER,
            port=settings.MAIL_PORT,
            username=settings.MAIL_USERNAME,
            password=settings.MAIL_PASSWORD,
            start_tls=True
        )
        print(f"Email sent with response: {response}")
        print(f"Email sent to {to_email}")
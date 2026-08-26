from app.domain.services.email_service import send_email

async def send_otp_email_handler(data:dict):
    email = data.get("email")
    body = data.get("otp")
    await send_email(to_email='email',body=body,subject='OTP Verification')

    print(f"sending OTP {body} to {email}")
    
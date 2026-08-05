import random
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional

from app.core.config import settings
from app.core.redis_client import redis_client


class EmailService:
    def __init__(self):
        self.host = settings.MAIL_HOST
        self.port = settings.MAIL_PORT
        self.username = settings.MAIL_USERNAME
        self.password = settings.MAIL_PASSWORD
        self.from_addr = settings.MAIL_FROM

    async def send_verification_code(self, email: str) -> bool:
        """发送验证码"""
        if not self.username or not self.password:
            return False

        code = str(random.randint(100000, 999999))
        # 存储验证码，5分钟过期
        await redis_client.setex(f"verify_code:{email}", 300, code)

        return await self._send_email(
            email,
            "【校园设备借用系统】验证码",
            f"您的验证码是：<b>{code}</b>，有效期5分钟。\n\n如非本人操作，请忽略此邮件。"
        )

    async def verify_code(self, email: str, code: str) -> bool:
        """验证验证码"""
        stored = await redis_client.get(f"verify_code:{email}")
        if not stored:
            return False
        return stored == code

    async def _send_email(self, to_addr: str, subject: str, body: str) -> bool:
        """发送邮件"""
        try:
            msg = MIMEMultipart()
            msg['From'] = self.from_addr
            msg['To'] = to_addr
            msg['Subject'] = subject

            msg.attach(MIMEText(body, 'html', 'utf-8'))

            server = smtplib.SMTP(self.host, self.port)
            server.starttls()
            server.login(self.username, self.password)
            server.send_message(msg)
            server.quit()
            return True
        except Exception as e:
            return False
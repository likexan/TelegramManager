
from telethon import TelegramClient
from telethon.errors import (
    FloodWaitError,
    RPCError,
    SessionPasswordNeededError
)

from config import TELEGRAM_API_ID, TELEGRAM_API_HASH


class TelegramAccountClient:

    def __init__(self, account_id, phone, session_path):

        if not TELEGRAM_API_ID or not TELEGRAM_API_HASH:
            raise RuntimeError(
                "Не указаны TELEGRAM_API_ID и TELEGRAM_API_HASH"
            )

        self.account_id = account_id
        self.phone = phone

        self.client = TelegramClient(
            str(session_path),
            int(TELEGRAM_API_ID),
            TELEGRAM_API_HASH,
            flood_sleep_threshold=0
        )

    async def connect(self):
        await self.client.connect()

        return await self.client.is_user_authorized()

    async def send_code(self):
        if not self.client.is_connected():
            await self.client.connect()

        if await self.client.is_user_authorized():
            raise RuntimeError("Аккаунт уже авторизован")

        return await self.client.send_code_request(
            self.phone
        )

    async def sign_in(self, code, phone_code_hash=None):
        try:
            return await self.client.sign_in(
                phone=self.phone,
                code=code,
                phone_code_hash=phone_code_hash
            )

        except SessionPasswordNeededError:
            raise

        except FloodWaitError:
            raise

        except RPCError:
            raise

    async def sign_in_password(self, password):
        return await self.client.sign_in(
            password=password
        )

    async def get_profile(self):
        if not await self.client.is_user_authorized():
            raise RuntimeError("Аккаунт не авторизован")

        user = await self.client.get_me()

        return {
            "telegram_id": user.id,
            "username": user.username,
            "first_name": user.first_name,
            "last_name": user.last_name,
            "phone": user.phone
        }

    async def disconnect(self):
        if self.client.is_connected():
            await self.client.disconnect()

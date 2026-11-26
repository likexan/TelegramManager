
import asyncio

from backend.telegram.connection_manager import connection_manager


class TelegramActions:

    def __init__(self):
        self.account_locks = {}

    def _get_lock(self, account_id):
        if account_id not in self.account_locks:
            self.account_locks[account_id] = asyncio.Lock()

        return self.account_locks[account_id]

    def _get_client(self, account_id):
        account_client = connection_manager.clients.get(account_id)

        if account_client is None:
            account_client = connection_manager.clients.get(str(account_id))

        if account_client is None:
            raise RuntimeError("Аккаунт не подключён")

        # Поддержка как прямого Telethon-клиента,
        # так и нашей обёртки TelegramAccountClient.
        candidates = [
            account_client,
            getattr(account_client, "client", None),
            getattr(account_client, "_client", None),
            getattr(account_client, "telegram_client", None)
        ]

        for client in candidates:
            if client is None:
                continue

            if all(
                hasattr(client, method)
                for method in (
                    "get_me",
                    "get_dialogs",
                    "get_entity",
                    "iter_messages",
                    "send_message"
                )
            ):
                if not client.is_connected():
                    raise RuntimeError("Нет активного подключения к Telegram")

                return client

        raise RuntimeError("Не удалось получить Telegram-клиент")

    async def get_profile(self, account_id):
        try:
            async with self._get_lock(account_id):
                client = self._get_client(account_id)
                user = await client.get_me()

                return {
                    "success": True,
                    "account_id": account_id,
                    "profile": {
                        "telegram_id": user.id,
                        "username": user.username,
                        "first_name": user.first_name,
                        "last_name": user.last_name,
                        "phone": user.phone,
                        "is_bot": user.bot
                    }
                }

        except Exception as error:
            return {
                "success": False,
                "account_id": account_id,
                "message": str(error)
            }

    async def get_dialogs(self, account_id, limit=50):
        try:
            limit = max(1, min(int(limit), 100))

            async with self._get_lock(account_id):
                client = self._get_client(account_id)
                dialogs = await client.get_dialogs(limit=limit)

                result = []

                for dialog in dialogs:
                    entity = dialog.entity

                    if getattr(entity, "bot", False):
                        dialog_type = "bot"
                    elif getattr(dialog, "is_user", False):
                        dialog_type = "user"
                    elif getattr(dialog, "is_group", False):
                        dialog_type = "group"
                    elif getattr(dialog, "is_channel", False):
                        dialog_type = "channel"
                    else:
                        dialog_type = "unknown"

                    result.append({
                        "id": dialog.id,
                        "name": dialog.name,
                        "username": getattr(entity, "username", None),
                        "type": dialog_type,
                        "unread_count": dialog.unread_count
                    })

                return {
                    "success": True,
                    "account_id": account_id,
                    "count": len(result),
                    "dialogs": result
                }

        except Exception as error:
            return {
                "success": False,
                "account_id": account_id,
                "message": str(error)
            }

    async def search_dialogs(self, account_id, query, limit=100):
        if not query or not query.strip():
            return {
                "success": False,
                "message": "Введите поисковый запрос"
            }

        result = await self.get_dialogs(account_id, limit)

        if not result["success"]:
            return result

        query = query.strip().casefold()

        matches = []

        for dialog in result["dialogs"]:
            name = (dialog["name"] or "").casefold()
            username = (dialog["username"] or "").casefold()

            if query in name or query in username:
                matches.append(dialog)

        return {
            "success": True,
            "account_id": account_id,
            "count": len(matches),
            "dialogs": matches
        }

    async def get_messages(self, account_id, peer, limit=20):
        try:
            limit = max(1, min(int(limit), 100))

            async with self._get_lock(account_id):
                client = self._get_client(account_id)
                entity = await client.get_entity(peer)

                messages = []

                async for message in client.iter_messages(
                    entity,
                    limit=limit
                ):
                    messages.append({
                        "id": message.id,
                        "date": (
                            message.date.isoformat()
                            if message.date else None
                        ),
                        "sender_id": message.sender_id,
                        "text": message.message or "",
                        "out": message.out
                    })

                return {
                    "success": True,
                    "account_id": account_id,
                    "count": len(messages),
                    "messages": messages
                }

        except Exception as error:
            return {
                "success": False,
                "account_id": account_id,
                "message": str(error)
            }

    async def send_message(self, account_id, peer, message):
        if not isinstance(message, str) or not message.strip():
            return {
                "success": False,
                "message": "Сообщение не может быть пустым"
            }

        if len(message) > 4096:
            return {
                "success": False,
                "message": "Сообщение превышает лимит в 4096 символов"
            }

        try:
            async with self._get_lock(account_id):
                client = self._get_client(account_id)
                entity = await client.get_entity(peer)

                sent_message = await client.send_message(
                    entity,
                    message
                )

                return {
                    "success": True,
                    "account_id": account_id,
                    "message_id": sent_message.id,
                    "message": "Сообщение отправлено"
                }

        except Exception as error:
            return {
                "success": False,
                "account_id": account_id,
                "message": str(error)
            }


telegram_actions = TelegramActions()

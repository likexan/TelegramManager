
class ActionExecutor:

    def __init__(self, actions):
        self.actions = actions

        self.available_actions = {
            "get_profile": self.actions.get_profile,
            "get_dialogs": self.actions.get_dialogs,
            "search_dialogs": self.actions.search_dialogs,
            "get_messages": self.actions.get_messages,
            "send_message": self.actions.send_message
        }

    async def execute(self, action, account_id, params=None):
        params = params or {}

        if action not in self.available_actions:
            raise ValueError(f"Неизвестное действие: {action}")

        handler = self.available_actions[action]

        result = await handler(
            account_id=account_id,
            **params
        )

        if not result.get("success"):
            raise RuntimeError(
                result.get("message", "Неизвестная ошибка")
            )

        return result


from backend.actions.actions import telegram_actions

action_executor = ActionExecutor(telegram_actions)

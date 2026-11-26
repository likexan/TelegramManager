
import asyncio
import threading
import webview

from pathlib import Path

from backend.core.application import application
from backend.core.api import DesktopAPI
from backend.tasks.scheduler import task_scheduler


BASE_DIR = Path(__file__).resolve().parent
FRONTEND_DIR = BASE_DIR / "frontend"
INDEX_FILE = FRONTEND_DIR / "index.html"


def start_async_loop(loop):
    asyncio.set_event_loop(loop)
    loop.run_forever()


def main():
    if not INDEX_FILE.exists():
        raise FileNotFoundError(
            f"Не найден интерфейс: {INDEX_FILE}"
        )

    application.start()

    loop = asyncio.new_event_loop()

    loop_thread = threading.Thread(
        target=start_async_loop,
        args=(loop,),
        daemon=True
    )

    loop_thread.start()

    api = DesktopAPI()
    api.set_loop(loop)

    try:
        # Запускаем планировщик в асинхронном цикле.
        future = asyncio.run_coroutine_threadsafe(
            task_scheduler.start(),
            loop
        )
        future.result(timeout=30)

        # Создаём главное окно приложения.
        webview.create_window(
            title="Telegram Account Manager",
            url=str(INDEX_FILE),
            js_api=api,
            width=1440,
            height=900,
            min_size=(1100, 700),
            background_color="#0b0d10"
        )

        webview.start(debug=True)

    except Exception:
        application.logger.exception(
            "Ошибка запуска desktop-приложения"
        )
        raise

    finally:
        try:
            future = asyncio.run_coroutine_threadsafe(
                application.shutdown(),
                loop
            )
            future.result(timeout=30)

        except Exception:
            application.logger.exception(
                "Ошибка завершения приложения"
            )

        loop.call_soon_threadsafe(loop.stop)
        loop_thread.join(timeout=5)

        if not loop.is_running():
            loop.close()


if __name__ == "__main__":
    main()

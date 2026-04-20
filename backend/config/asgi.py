import asyncio
import logging
import os

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.base')

from channels.auth import AuthMiddlewareStack
from channels.routing import ProtocolTypeRouter, URLRouter
from django.core.asgi import get_asgi_application
from django.urls import path


logger = logging.getLogger(__name__)

django_asgi_app = get_asgi_application()


async def supervisor(name: str, coro_fn):
    """Супервизор для отслеживания статуса задач и перезапускает в случае их неккоректности"""
    backoff = 1
    while True:
        logger.info("Запуск фоновой задачи: %s", name)
        try:
            await coro_fn()
        except asyncio.CancelledError:
            logger.info("Задача отменена: %s", name)
            raise
        except Exception:
            logger.exception("Фоновая задача провалена [%s]. Перезапуск через [%ds]", name, backoff)
            await asyncio.sleep(backoff)
            backoff = min(backoff * 2, 30)


from telemetry.services.consumers import TelemetryConsumer, AlertConsumer, PingConsumer
from telemetry.services.mqtt_consumer import run_mqtt_consumer
from telemetry.services.buffer_flusher import run_buffer_flusher

class LifespanHandler:
    def __init__(self, app):
        self.app = app
        self._tasks: list[asyncio.Task] = []
        self._started = False

    async def __call__(self, scope, receive, send):
        if scope["type"] == "lifespan":
            await self._handle_lifespan(receive, send)
        else:
            await self._ensure_started()
            await self.app(scope, receive, send)

    async def _ensure_started(self):
        if not self._started:
            self._started = True
            logger.info("Запуск задач")
            await self._startup()

    async def _handle_lifespan(self, receive, send):
        while True:
            message = await receive()
            if message["type"] == "lifespan.startup":
                try:
                    self._started = True
                    await self._startup()
                    await send({"type": "lifespan.startup.complete"})
                    logger.info("Lifespan запущен")
                except Exception:
                    logger.exception("Lifespan запуск провален!")
                    await send({"type": "lifespan.startup.failed"})
            elif message["type"] == "lifespan.shutdown":
                await self._shutdown()
                await send({"type": "lifespan.shutdown.complete"})
                return

    async def _startup(self):
        """Создаем задачи"""
        self._tasks.append(
            asyncio.create_task(supervisor("mqtt_consumer", run_mqtt_consumer), name="mqtt_consumer")
        )
        self._tasks.append(
            asyncio.create_task(supervisor("buffer_flusher", run_buffer_flusher), name="buffer_flusher")
        )

    async def _shutdown(self):
        for task in self._tasks:
            task.cancel()
        if self._tasks:
            await asyncio.gather(*self._tasks, return_exceptions=True)
        logger.info("Задачи остановлены")


application = LifespanHandler(
    ProtocolTypeRouter({
        "http": django_asgi_app,
        "websocket": AuthMiddlewareStack(
            URLRouter([
                path("ws/telemetry/", TelemetryConsumer.as_asgi()),
                path("ws/alerts/", AlertConsumer.as_asgi()),
                path("ws/ping/", PingConsumer.as_asgi()),
            ])
        ),
    })
)

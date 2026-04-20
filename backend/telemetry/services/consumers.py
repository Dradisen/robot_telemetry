import asyncio
import json
import logging

from channels.generic.websocket import AsyncWebsocketConsumer

logger = logging.getLogger(__name__)


class TelemetryConsumer(AsyncWebsocketConsumer):
    """Вебсокет по работе с телеметрией роботов"""
    
    async def connect(self):
        try:
            await self.channel_layer.group_add("telemetry", self.channel_name)
        except Exception as exc:
            logger.error("TelemetryConsumer: ошибка канала: [%s]", exc)
            await self.close()
            return
        await self.accept()
        self._buffer: dict = {}
        self._broadcast_task = asyncio.create_task(self._broadcast_loop())
        logger.debug("Telemetry канал подключен: %s", self.channel_name)

    async def disconnect(self, code):
        self._broadcast_task.cancel()
        await self.channel_layer.group_discard("telemetry", self.channel_name)
        logger.debug("Telemetry канал прерван: %s", self.channel_name)

    async def telemetry_update(self, event):
        for robot_id, data in event.get("robots", {}).items():
            self._buffer[robot_id] = data

    async def _broadcast_loop(self):
        while True:
            await asyncio.sleep(1)
            if self._buffer:
                try:
                    await self.send(json.dumps({
                        "type": "telemetry",
                        "robots": self._buffer,
                    }))
                    self._buffer = {}
                except Exception as exc:
                    logger.warning("Telemetry ошибка: [%s]", exc)


class PingConsumer(AsyncWebsocketConsumer):
    """Вебсокет по работе с пингом. Технический класс"""
    
    async def connect(self):
        await self.accept()
        logger.debug("Ping on: %s", self.channel_name)

    async def disconnect(self, code):
        logger.debug("Ping off: %s", self.channel_name)

    async def receive(self, text_data=None, bytes_data=None):
        try:
            msg = json.loads(text_data or "{}")
        except json.JSONDecodeError:
            return
        if msg.get("type") == "ping":
            await self.send(json.dumps({"type": "pong", "ts": msg.get("ts")}))


class AlertConsumer(AsyncWebsocketConsumer):
    """Вебсокет по работе с алертами"""
    
    async def connect(self):
        try:
            await self.channel_layer.group_add("alerts", self.channel_name)
        except Exception as exc:
            logger.error("AlertConsumer: ошибка: [%s]", exc)
            await self.close()
            return
        await self.accept()
        logger.debug("Алерт канал подключен: [%s]", self.channel_name)

    async def disconnect(self, code):
        await self.channel_layer.group_discard("alerts", self.channel_name)

    async def receive(self, text_data=None, bytes_data=None):
        pass

    async def alert_new(self, event):
        try:
            await self.send(json.dumps({
                "type": "alert",
                "alert": event["alert"],
            }))
        except Exception as exc:
            logger.warning("Ошибка в алерт: [%s]", exc)

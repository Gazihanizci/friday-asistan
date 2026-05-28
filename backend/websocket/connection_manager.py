import json
from fastapi import WebSocket
from typing import List, Dict, Any
from backend.core.logger import logger, ws_log_handler

class ConnectionManager:
    def __init__(self):
        # Active websocket connections
        self.active_connections: List[WebSocket] = []
        
        # Link logging ws handler to our broadcast
        ws_log_handler.add_listener(self.send_log_to_all)
        
        # Link confirmation layer callbacks
        from backend.security.confirmation_layer import confirmation_layer
        confirmation_layer.send_callback = self.send_confirmation_websocket

    async def send_confirmation_websocket(self, confirmation_id: str, payload: dict):
        """
        ConfirmationManager tarafından tetiklenir, onay isteğini WebSocket ile dağıtır.
        """
        logger.info(f"WebSocket ile onay isteği yayınlanıyor (ID: {confirmation_id})")
        await self.broadcast(payload)

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        logger.info(f"Yeni WebSocket bağlantısı kuruldu. Toplam Aktif: {len(self.active_connections)}")

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
            logger.info(f"WebSocket bağlantısı kapandı. Kalan Aktif: {len(self.active_connections)}")

    async def send_personal_message(self, message: Dict[str, Any], websocket: WebSocket):
        """
        Spesifik bir istemciye mesaj gönderir.
        """
        try:
            await websocket.send_json(message)
        except Exception:
            pass

    async def broadcast(self, message: Dict[str, Any]):
        """
        Bağlı tüm istemcilere mesaj yayınlar.
        """
        if not self.active_connections:
            return
            
        disconnected = []
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception:
                disconnected.append(connection)

        for conn in disconnected:
            self.disconnect(conn)

    def send_log_to_all(self, log_message: str):
        """
        Log handler tarafından tetiklenen callback. 
        Asenkron döngüde çalıştırmak için asyncio task oluşturulur.
        """
        import asyncio
        if self.active_connections:
            try:
                # Get the running event loop and schedule broadcast
                loop = asyncio.get_event_loop()
                if loop.is_running():
                    loop.create_task(self.broadcast({
                        "type": "log",
                        "data": log_message
                    }))
            except Exception:
                pass

ws_manager = ConnectionManager()

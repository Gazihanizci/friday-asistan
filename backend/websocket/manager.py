import json
from fastapi import WebSocket, WebSocketDisconnect
from typing import List
from backend.core.logger import logger, ws_log_handler
from backend.background.system_monitor_agent import system_monitor_agent
from backend.security.confirmation_layer import confirmation_manager

class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []
        
        # Setup telemetry listeners
        system_monitor_agent.add_listener(self.broadcast_sync)
        
        # Setup log listeners to stream server logs to frontend
        ws_log_handler.add_listener(self.broadcast_log)
        
        # Connect confirmation manager callbacks
        confirmation_manager.send_callback = self.request_confirmation_websocket

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        logger.info(f"Yeni WebSocket bağlantısı kabul edildi. Toplam aktif: {len(self.active_connections)}")

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
            logger.info(f"WebSocket bağlantısı kapatıldı. Kalan aktif: {len(self.active_connections)}")

    async def send_personal_message(self, message: dict, websocket: WebSocket):
        try:
            await websocket.send_json(message)
        except Exception as e:
            logger.error(f"WebSocket mesajı gönderilemedi: {e}")

    async def broadcast(self, message: dict):
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception:
                pass

    def broadcast_sync(self, message: dict):
        """
        Asenkron döngüde olmayan arka plan servislerinin senkron yayın yapması için yardımcı.
        """
        import asyncio
        try:
            loop = asyncio.get_running_loop()
            if loop.is_running():
                loop.create_task(self.broadcast(message))
        except RuntimeError:
            pass

    def broadcast_log(self, log_line: str):
        """
        Log satırını arayüze yayınlar.
        """
        self.broadcast_sync({
            "type": "log_entry",
            "log": log_line
        })

    async def request_confirmation_websocket(self, confirmation_id: str, payload: dict):
        """
        ConfirmationManager tarafından çağrılır, onay isteklerini WS üzerinden yayınlar.
        """
        await self.broadcast(payload)

    async def handle_message(self, websocket: WebSocket, data: str):
        """
        İstemciden gelen mesajları işler ve yönlendirir.
        """
        try:
            message = json.loads(data)
            msg_type = message.get("type")
            
            logger.info(f"WebSocket mesajı alındı. Tip: {msg_type}")
            
            if msg_type == "command":
                command_text = message.get("text", "")
                
                # Execute pipeline asynchrnously to not block socket loop
                asyncio.create_task(self._execute_and_reply(command_text, websocket))
                
            elif msg_type == "confirmation_response":
                conf_id = message.get("id")
                approved = message.get("approved", False)
                confirmation_manager.resolve_confirmation(conf_id, approved)
                
            else:
                logger.warning(f"Bilinmeyen websocket mesaj tipi: {msg_type}")
                
        except json.JSONDecodeError:
            logger.error("Gelen websocket mesajı JSON formatında değil.")
        except Exception as e:
            logger.error(f"WebSocket mesajı işlenirken hata: {e}")

    async def _execute_and_reply(self, command_text: str, websocket: WebSocket):
        from backend.pipeline.pipeline import command_pipeline
        # Add command to memory short_term
        from backend.memory.memory_manager import memory_manager
        memory_manager.add_to_short_term("user", command_text)
        
        # Run command
        result = await command_pipeline.process_command(command_text)
        
        # Add response to memory
        response_text = result.get("response_text", "Bir hata oluştu.")
        memory_manager.add_to_short_term("assistant", response_text)
        
        # Reply
        await self.send_personal_message({
            "type": "command_result",
            "result": result
        }, websocket)

websocket_manager = ConnectionManager()
import asyncio

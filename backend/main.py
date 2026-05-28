import uvicorn
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
import json
import asyncio

# Ensure all tools are imported so they register themselves with tool_registry
import backend.tools.system_tool
import backend.tools.browser_tool
import backend.tools.volume_tool
import backend.tools.file_tool
import backend.tools.developer_tool

# Import modules
from backend.core.config import settings
from backend.core.logger import logger
from backend.api.endpoints import router as api_router
from backend.websocket.connection_manager import ws_manager
from backend.pipeline.coordinator import pipeline_coordinator
from backend.security.confirmation_layer import confirmation_layer
from backend.background.scheduler import background_scheduler
from backend.background.system_monitor_agent import register_system_monitor
from backend.background.reminder_agent import register_proactive_agents

app = FastAPI(
    title=settings.app_name,
    version=settings.version,
    description="FRIDAY AI Desktop Assistant Backend Platform"
)

# CORS configurations for React client
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In development, allow all
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount REST API
app.include_router(api_router)

@app.on_event("startup")
async def startup_event():
    logger.info("FRIDAY sunucu başlatılıyor...")
    
    # 1. Register background agents
    register_system_monitor()
    register_proactive_agents()
    
    # 2. Start scheduler
    background_scheduler.start()
    logger.info("FRIDAY başarıyla hazırlandı ve çalışıyor.")

@app.on_event("shutdown")
async def shutdown_event():
    logger.info("FRIDAY sunucu kapatılıyor...")
    await background_scheduler.stop()
    logger.info("FRIDAY durduruldu.")

@app.get("/")
def read_root():
    return {"message": "FRIDAY AI Desktop Assistant Backend is running.", "status": "online"}

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await ws_manager.connect(websocket)
    
    try:
        while True:
            # Receive text payload
            data_text = await websocket.receive_text()
            try:
                data = json.loads(data_text)
            except json.JSONDecodeError:
                await ws_manager.send_personal_message({
                    "type": "error",
                    "message": "Geçersiz JSON formatı."
                }, websocket)
                continue

            msg_type = data.get("type")
            
            if msg_type == "command":
                command_text = data.get("text", "")
                if not command_text:
                    continue

                # Status callback to report workflow / plan step changes
                async def ws_status_callback(status_data: dict):
                    await ws_manager.send_personal_message({
                        "type": "status_update",
                        "data": status_data
                    }, websocket)

                # Run command in background task so we don't block socket receiving
                async def run_pipeline():
                    try:
                        response = await pipeline_coordinator.process_command(
                            command_text=command_text,
                            status_callback=ws_status_callback
                        )
                        # Send execution response back
                        await ws_manager.send_personal_message(response, websocket)
                    except Exception as e:
                        logger.error(f"WebSocket komut yürütme hatası: {e}")
                        await ws_manager.send_personal_message({
                            "type": "response",
                            "message": f"Komut işlenirken hata oluştu: {str(e)}",
                            "intent": "unknown"
                        }, websocket)

                asyncio.create_task(run_pipeline())

            elif msg_type == "confirmation_response":
                tx_id = data.get("transaction_id") or data.get("id")
                confirmed = data.get("confirmed")
                if confirmed is None:
                    confirmed = data.get("approved", False)
                
                if not tx_id:
                    continue

                async def run_confirm():
                    success, res_packet = await confirmation_layer.resolve_confirmation(tx_id, confirmed)
                    if success:
                        # Send execution response back
                        await ws_manager.send_personal_message(res_packet, websocket)
                    else:
                        await ws_manager.send_personal_message({
                            "type": "response",
                            "message": f"Onay işlemi başarısız: {res_packet}",
                            "intent": "unknown"
                        }, websocket)

                asyncio.create_task(run_confirm())

            else:
                await ws_manager.send_personal_message({
                    "type": "error",
                    "message": f"Bilinmeyen websocket mesaj tipi: {msg_type}"
                }, websocket)

    except WebSocketDisconnect:
        ws_manager.disconnect(websocket)
    except Exception as e:
        logger.error(f"WebSocket bağlantısında beklenmedik hata: {e}")
        ws_manager.disconnect(websocket)

if __name__ == "__main__":
    uvicorn.run(
        "backend.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug
    )

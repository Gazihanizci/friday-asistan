from fastapi import APIRouter, Depends, HTTPException
from typing import List, Dict, Any
from pydantic import BaseModel
from backend.tools.registry import tool_registry
from backend.memory.memory_manager import memory_manager
from backend.database.database_manager import db_manager
from backend.background.scheduler import background_scheduler

router = APIRouter(prefix="/api")

class MemoryUpdateSchema(BaseModel):
    key: str
    value: str
    category: str = "long_term"
    meta_data: Dict[str, Any] = None

@router.get("/status")
async def get_system_status():
    """
    Sistem ve çalışma durumu bilgilerini döner.
    """
    agents = background_scheduler.list_agents()
    return {
        "status": "online",
        "app_name": "FRIDAY",
        "version": "0.1.0",
        "language": "tr",
        "background_agents": agents,
        "database_connected": True
    }

@router.get("/tools")
async def list_tools():
    """
    Sistemde kayıtlı olan tüm araçları ve parametre şemalarını listeler.
    """
    return tool_registry.list_tools()

@router.get("/memory")
async def get_memory():
    """
    Tüm hafıza katmanlarının (kısa vadeli, uzun vadeli, epizodik, anlamsal) durumunu döner.
    """
    return memory_manager.get_all_memory_state()

@router.post("/memory")
async def update_memory(data: MemoryUpdateSchema):
    """
    Kalıcı hafızaya yeni bir kayıt ekler veya günceller.
    """
    record = memory_manager.long_term.set(
        key=data.key,
        value=data.value,
        category=data.category,
        meta_data=data.meta_data
    )
    if not record:
        raise HTTPException(status_code=500, detail="Hafıza kaydı güncellenemedi.")
    return {"success": True, "message": "Hafıza başarıyla güncellendi."}

@router.get("/history")
async def get_command_history(limit: int = 50):
    """
    Geçmişte işlenmiş olan komutların listesini döner.
    """
    history = db_manager.get_command_history(limit=limit)
    return [
        {
            "id": h.id,
            "command_text": h.command_text,
            "intent": h.intent,
            "status": h.status,
            "response_text": h.response_text,
            "created_at": h.created_at.isoformat()
        }
        for h in history
    ]

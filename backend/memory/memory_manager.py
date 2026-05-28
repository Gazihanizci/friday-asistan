import json
from typing import Dict, Any, List, Optional
from backend.database.database_manager import db_manager
from backend.core.logger import logger

class MemoryManager:
    def __init__(self, max_short_term_size: int = 20):
        self.max_short_term_size = max_short_term_size
        # Short-term chat history context: list of dicts {"role": "user"|"assistant", "content": "..."}
        self._short_term_history: List[Dict[str, str]] = []

    def add_to_short_term(self, role: str, content: str):
        """
        Kısa vadeli konuşma hafızasına yeni bir mesaj ekler.
        """
        self._short_term_history.append({"role": role, "content": content})
        # Truncate if exceeds limit
        if len(self._short_term_history) > self.max_short_term_size:
            self._short_term_history.pop(0)
        logger.debug(f"Kısa vadeli hafızaya eklendi ({role}): {content[:30]}...")

    def get_short_term_history(self) -> List[Dict[str, str]]:
        """
        Kısa vadeli konuşma hafızasını döner.
        """
        return self._short_term_history

    def clear_short_term(self):
        """
        Kısa vadeli hafızayı temizler.
        """
        self._short_term_history.clear()
        logger.info("Kısa vadeli hafıza temizlendi.")

    def get_long_term(self, key: str) -> Optional[str]:
        """
        Veritabanından uzun vadeli hafıza kaydı çeker.
        """
        records = db_manager.get_memory_records()
        for r in records:
            if r.key == key:
                return r.value
        return None

    def set_long_term(self, key: str, value: str, category: str = "long_term", meta_data: dict = None) -> bool:
        """
        Veritabanına uzun vadeli hafıza kaydı kaydeder.
        """
        record = db_manager.set_memory_record(key, value, category, meta_data)
        return record is not None

    def get_all_records(self) -> List[Dict[str, Any]]:
        """
        Tüm hafıza kayıtlarını (veri tabanındaki) listeler.
        """
        records = db_manager.get_memory_records()
        result = []
        for r in records:
            meta = {}
            if r.meta_data:
                try:
                    meta = json.loads(r.meta_data)
                except Exception:
                    meta = {"raw": r.meta_data}
            result.append({
                "id": r.id,
                "key": r.key,
                "value": r.value,
                "category": r.category,
                "meta_data": meta,
                "created_at": r.created_at.isoformat() if r.created_at else None,
                "updated_at": r.updated_at.isoformat() if r.updated_at else None
            })
        return result

memory_manager = MemoryManager()

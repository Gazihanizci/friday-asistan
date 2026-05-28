import os
import sys
import ctypes
import time
from typing import Dict, Any
from backend.tools.base import BaseTool
from backend.core.logger import logger

class VolumeTool(BaseTool):
    def __init__(self):
        super().__init__(
            name="volume_set",
            description="Sistem ses seviyesini ayarlar (0 - 100 arası).",
            permission_level="LOW"
        )

    def get_schema(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "level": {
                    "type": "integer",
                    "description": "0 ile 100 arasında bir ses seviyesi değeri"
                }
            },
            "required": ["level"]
        }

    async def execute(self, **kwargs) -> Dict[str, Any]:
        level = kwargs.get("level")
        action = kwargs.get("action")
        
        if level is None:
            if action == "mute":
                level = 0
            elif action == "unmute":
                level = 30
            else:
                return {"success": False, "error": "Level veya geçerli bir action parametresi eksik."}
        
        try:
            level = int(level)
            level = max(0, min(100, level))
        except ValueError:
            return {"success": False, "error": "Geçersiz ses seviyesi değeri."}

        # Check if platform is Windows
        if sys.platform == "win32":
            try:
                # Zero-dependency Windows Volume control
                # 1. Unmute first
                # VK_VOLUME_MUTE = 0xAD
                # 2. Press Volume Down 50 times to force 0% (each press changes volume by 2%)
                # VK_VOLUME_DOWN = 0xAE
                # 3. Press Volume Up level//2 times
                # VK_VOLUME_UP = 0xAF
                
                # DLL reference
                user32 = ctypes.windll.user32
                
                # Send volume down 50 times to ensure 0%
                for _ in range(50):
                    user32.keybd_event(0xAE, 0, 0, 0) # press
                    user32.keybd_event(0xAE, 0, 2, 0) # release
                
                # Send volume up to target level (level // 2 times)
                presses = level // 2
                for _ in range(presses):
                    user32.keybd_event(0xAF, 0, 0, 0) # press
                    user32.keybd_event(0xAF, 0, 2, 0) # release
                
                logger.info(f"Windows ses seviyesi ayarlandı: %{level}")
                return {"success": True, "message": f"Ses seviyesi %{level} yapıldı."}
            except Exception as e:
                logger.error(f"Windows ses seviyesi ayarlanırken hata: {e}")
                return {"success": False, "error": f"Sistem sesi ayarlanamadı: {e}"}
        else:
            # Fallback/Mock for non-windows
            logger.info(f"Windows dışı platform. Ses seviyesi simüle edildi: %{level}")
            return {"success": True, "message": f"[Simüle] Ses seviyesi %{level} yapıldı (Windows dışı işletim sistemi)."}

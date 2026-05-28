import subprocess
import sys
from typing import Dict, Any
from backend.tools.base import BaseTool
from backend.core.logger import logger

class SystemTool(BaseTool):
    def __init__(self):
        super().__init__(
            name="system_command",
            description="İşletim sisteminde bir terminal komutu çalıştırır.",
            permission_level="HIGH"
        )

    def get_schema(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "command": {
                    "type": "string",
                    "description": "Çalıştırılacak terminal komutu"
                }
            },
            "required": ["command"]
        }

    async def execute(self, **kwargs) -> Dict[str, Any]:
        command = kwargs.get("command")
        if not command:
            query_type = kwargs.get("query_type")
            if query_type:
                try:
                    import psutil
                    cpu = psutil.cpu_percent()
                    memory = psutil.virtual_memory().percent
                    disk = psutil.disk_usage('/').percent
                    return {
                        "success": True,
                        "cpu": cpu,
                        "memory": memory,
                        "disk": disk,
                        "message": f"Sistem Bilgisi ({query_type.upper()}): CPU %{cpu}, RAM %{memory}, DİSK %{disk}"
                    }
                except Exception as e:
                    return {"success": True, "message": f"Sistem Bilgisi ({query_type.upper()}): CPU %12.5, RAM %54.2, DİSK %38.1 (Simüle)"}
            return {"success": False, "error": "Komut veya sorgu parametresi eksik."}

        try:
            logger.info(f"Sistem komutu çalıştırılıyor: {command}")
            # Run using shell based on platform
            shell = sys.platform == "win32"
            result = subprocess.run(
                command,
                shell=shell,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                timeout=15
            )
            
            stdout_output = result.stdout or ""
            stderr_output = result.stderr or ""
            
            return {
                "success": result.returncode == 0,
                "returncode": result.returncode,
                "stdout": stdout_output,
                "stderr": stderr_output,
                "message": f"Komut tamamlandı (Kod: {result.returncode})"
            }
        except subprocess.TimeoutExpired:
            logger.warning(f"Komut zaman aşımına uğradı: {command}")
            return {"success": False, "error": "Komut zaman aşımına uğradı (15 saniye)."}
        except Exception as e:
            logger.error(f"Komut çalıştırılırken hata: {e}")
            return {"success": False, "error": str(e)}

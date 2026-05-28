import subprocess
import os
import shutil
from typing import Dict, Any
from pathlib import Path
from backend.tools.base import BaseTool
from backend.core.logger import logger

class DeveloperTool(BaseTool):
    def __init__(self):
        super().__init__(
            name="developer_control",
            description="Yazılımcı iş akışlarını otomatikleştirir: VS Code açma veya terminal komutları çalıştırma.",
            permission_level="HIGH"
        )
        self.parameter_schema = {
            "type": "object",
            "properties": {
                "action": {
                    "type": "string",
                    "enum": ["open_project", "run_command"],
                    "description": "Yapılacak işlem"
                },
                "project_path": {
                    "type": "string",
                    "description": "Açılacak projenin dizin yolu"
                },
                "command": {
                    "type": "string",
                    "description": "Çalıştırılacak terminal komutu (örn. 'npm run dev' veya 'git status')"
                },
                "cwd": {
                    "type": "string",
                    "description": "Komutun çalıştırılacağı dizin (varsayılan: aktif çalışma dizini)"
                }
            },
            "required": ["action"]
        }
        self.examples = ["VS Code'da projemi aç", "npm run dev komutunu çalıştır", "git status komutunu çalıştır"]

    def get_schema(self) -> Dict[str, Any]:
        return self.parameter_schema

    async def execute(self, action: str = "open_project", project_path: str = None, command: str = None, cwd: str = None, **kwargs) -> Dict[str, Any]:
        logger.info(f"DeveloperTool çalıştırılıyor: action={action}, project_path={project_path}, command={command}")
        
        try:
            if action == "open_project":
                if project_path:
                    project_path = project_path.strip('\'"')
                else:
                    # Default workspace as project
                    project_path = str(Path(__file__).resolve().parent.parent.parent)
                
                p = Path(project_path)
                if not p.exists():
                    return {"success": False, "data": {}, "message": f"Dizin bulunamadı: {project_path}"}
                
                # Try to open VS Code directly using shell command resolution
                try:
                    subprocess.Popen(["code", str(p.absolute())], shell=True)
                    msg = f"'{p.name}' projesi VS Code ile açılıyor."
                except Exception as e:
                    msg = f"VS Code başlatılamadı, fakat proje dizini tespit edildi: '{p.absolute()}'. Hata: {e}"
                
                return {"success": True, "data": {"project_path": str(p.absolute())}, "message": msg}
                
            elif action == "run_command":
                if not command:
                    return {"success": False, "data": {}, "message": "Çalıştırılacak komut belirtilmelidir."}
                
                run_cwd = cwd if cwd else str(Path(__file__).resolve().parent.parent.parent)
                
                # Safe execution with subprocess
                # In production, security sandbox checks this before running.
                logger.info(f"Komut çalıştırılıyor CWD={run_cwd}: {command}")
                
                # Execute command
                process = subprocess.run(
                    command,
                    shell=True,
                    cwd=run_cwd,
                    capture_output=True,
                    text=True,
                    timeout=15  # Limit duration to prevent hangs
                )
                
                success = process.returncode == 0
                stdout = process.stdout
                stderr = process.stderr
                
                logger.info(f"Komut çıkış kodu: {process.returncode}")
                
                return {
                    "success": success,
                    "data": {
                        "exit_code": process.returncode,
                        "stdout": stdout,
                        "stderr": stderr
                    },
                    "message": f"Komut çalıştırıldı. Çıkış Kodu: {process.returncode}.\nÇıktı:\n{stdout[:300]}"
                }
                
            else:
                return {"success": False, "data": {}, "message": f"Bilinmeyen aksiyon: {action}"}

        except subprocess.TimeoutExpired:
            logger.error("Komut zaman aşımına uğradı.")
            return {"success": False, "data": {}, "message": "Hata: Komut çalıştırılırken zaman aşımına uğradı (Max: 15 sn)."}
        except Exception as e:
            logger.error(f"Geliştirici işlemi sırasında hata: {e}")
            return {
                "success": False,
                "data": {},
                "message": f"İşlem başarısız oldu: {str(e)}"
            }

# Kayıt
from backend.tools.registry import tool_registry
tool_registry.register(DeveloperTool())

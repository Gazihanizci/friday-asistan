import os
from typing import Dict, Any
from pathlib import Path
from backend.tools.base import BaseTool
from backend.core.logger import logger

class FileTool(BaseTool):
    def __init__(self):
        super().__init__(
            name="file_operation",
            description="Dosya okuma, yazma ve listeleme işlemlerini gerçekleştirir.",
            permission_level="MEDIUM"
        )

    def get_schema(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "action": {
                    "type": "string",
                    "enum": ["read", "write", "list", "open"],
                    "description": "Yapılacak dosya işlemi (read: okuma, write: yazma, list: dizin listeleme, open: sistemde açma)"
                },
                "path": {
                    "type": "string",
                    "description": "Dosya veya dizin yolu (mutlak veya çalışma dizinine göre)"
                },
                "content": {
                    "type": "string",
                    "description": "Dosyaya yazılacak içerik (yalnızca write işlemi için gereklidir)"
                }
            },
            "required": ["action", "path"]
        }

    async def execute(self, **kwargs) -> Dict[str, Any]:
        action = kwargs.get("action")
        path_str = kwargs.get("path")
        content = kwargs.get("content", "")

        if path_str:
            path_str = path_str.strip('\'"')

        if not action or not path_str:
            return {"success": False, "error": "Parametreler eksik: action ve path gereklidir."}

        target_path = Path(path_str).resolve()
        
        try:
            if action == "read":
                if not target_path.exists():
                    return {"success": False, "error": f"Dosya bulunamadı: {path_str}"}
                if not target_path.is_file():
                    return {"success": False, "error": f"Belirtilen yol bir dosya değil: {path_str}"}
                
                with open(target_path, "r", encoding="utf-8") as f:
                    data = f.read()
                return {"success": True, "content": data, "message": f"Dosya okundu: {path_str}"}

            elif action == "write":
                # Ensure parent directories exist
                target_path.parent.mkdir(parents=True, exist_ok=True)
                with open(target_path, "w", encoding="utf-8") as f:
                    f.write(content)
                return {"success": True, "message": f"Dosya başarıyla yazıldı: {path_str}"}

            elif action == "list":
                if not target_path.exists():
                    return {"success": False, "error": f"Dizin bulunamadı: {path_str}"}
                if not target_path.is_dir():
                    return {"success": False, "error": f"Belirtilen yol bir dizin değil: {path_str}"}
                
                items = os.listdir(target_path)
                item_details = []
                for item in items:
                    item_path = target_path / item
                    item_details.append({
                        "name": item,
                        "is_dir": item_path.is_dir(),
                        "size": item_path.stat().st_size if item_path.is_file() else None
                    })
                return {"success": True, "items": item_details, "message": f"Dizin listelendi: {path_str}"}

            elif action == "open":
                if not target_path.exists():
                    return {"success": False, "error": f"Dosya bulunamadı: {path_str}"}
                
                import sys
                import subprocess
                if sys.platform == "win32":
                    os.startfile(target_path)
                elif sys.platform == "darwin":
                    subprocess.Popen(["open", str(target_path)])
                else:
                    subprocess.Popen(["xdg-open", str(target_path)])
                return {"success": True, "message": f"Dosya açıldı: {path_str}"}

            else:
                return {"success": False, "error": f"Bilinmeyen eylem: {action}"}
                
        except Exception as e:
            logger.error(f"Dosya işlemi ({action}) sırasında hata ({path_str}): {e}")
            return {"success": False, "error": str(e)}

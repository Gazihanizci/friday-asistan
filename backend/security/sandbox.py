import subprocess
import tempfile
import os
import sys
from typing import Dict, Any
from backend.core.logger import logger
from backend.core.config import settings

class SandboxRunner:
    @staticmethod
    def run_python_code(code: str) -> Dict[str, Any]:
        """
        Verilen Python kodunu izole bir geçici dosyada çalıştırır.
        """
        if not settings.sandbox_enabled:
            logger.warning("Sandbox devre dışı! Kod ana süreçte çalıştırılacak.")
            # Execute with caution or run as standard process
        
        # Write code to a temp file
        temp_dir = settings.workspace_dir / "data" / "sandbox"
        temp_dir.mkdir(exist_ok=True)
        
        fd, temp_path = tempfile.mkstemp(suffix=".py", dir=temp_dir)
        try:
            with os.fdopen(fd, 'w', encoding='utf-8') as f:
                f.write(code)
            
            logger.info(f"Sandbox kod çalıştırılıyor: {temp_path}")
            # Run code in a clean environment in a separate process
            # Restrict environment variables for basic isolation
            clean_env = {
                "PATH": os.environ.get("PATH", ""),
                "SYSTEMROOT": os.environ.get("SYSTEMROOT", ""),
                "TEMP": os.environ.get("TEMP", ""),
                "TMP": os.environ.get("TMP", ""),
            }
            
            result = subprocess.run(
                [sys.executable, temp_path],
                env=clean_env,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                timeout=10
            )
            
            return {
                "success": result.returncode == 0,
                "stdout": result.stdout,
                "stderr": result.stderr,
                "returncode": result.returncode
            }
            
        except subprocess.TimeoutExpired:
            logger.error("Sandbox kod çalıştırma zaman aşımına uğradı (10sn)")
            return {"success": False, "error": "Zaman aşımı (10 saniye)"}
        except Exception as e:
            logger.error(f"Sandbox çalıştırılırken hata: {e}")
            return {"success": False, "error": str(e)}
        finally:
            # Clean up temp file
            try:
                os.remove(temp_path)
            except Exception:
                pass

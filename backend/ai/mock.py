import re
import json
from typing import Dict, Any, List
from backend.ai.base import BaseAIProvider
from backend.core.logger import logger

class MockAIProvider(BaseAIProvider):
    async def generate(self, prompt: str, system_prompt: str = None) -> str:
        logger.info(f"[Mock AI] generate çağrıldı. Prompt: {prompt}")
        
        prompt_lower = prompt.lower()
        if "merhaba" in prompt_lower or "selam" in prompt_lower:
            return "Merhaba! Ben FRIDAY. Size nasıl yardımcı olabilirim?"
        elif "nasılsın" in prompt_lower:
            return "Harikayım! Sistemlerim aktif ve sizi dinliyorum. Siz nasılsınız?"
        elif "kimsin" in prompt_lower:
            return "Ben FRIDAY, yerel AI masaüstü asistanıyım. Bilgisayarınızı sesli veya yazılı komutlarla yönetmenize yardımcı olurum."
        else:
            return f"Anladım, '{prompt}' talebinizle ilgili işlem yapabilirim."

    async def analyze_command(self, text: str, tools_schema: List[dict]) -> Dict[str, Any]:
        logger.info(f"[Mock AI] analyze_command çağrıldı. Metin: {text}")
        
        text_lower = text.lower()
        
        # Default fallback
        result = {
            "intent": "chat",
            "parameters": {},
            "matched_tool": None,
            "explanation": "Sizinle sohbet ediyorum."
        }

        # 1. Volume setting
        volume_match = re.search(r"ses(?:ini)?\s*(%?\d+|\d+%?)\s*(?:yap|ayarla)", text_lower)
        if not volume_match:
            # check alternative "ses seviyesini 50 yap"
            volume_match = re.search(r"ses seviyesini\s*(%?\d+|\d+%?)\s*yap", text_lower)
        
        if volume_match:
            val_str = volume_match.group(1).replace("%", "")
            try:
                level = int(val_str)
                result["intent"] = "volume_set"
                result["parameters"] = {"level": level}
                result["matched_tool"] = "volume_set"
                result["explanation"] = f"Ses seviyesini %{level} olarak ayarlıyorum."
                return result
            except ValueError:
                pass

        # 2. Browser opening
        browser_match = re.search(r"(?:tarayıcıda|tarayıcıdan)?\s*([a-zA-Z0-9.-]+\.[a-zA-Z]{2,6})\s*(?:adresini)?\s*(?:aç|git)", text_lower)
        if not browser_match:
            browser_match = re.search(r"([a-zA-Z0-9.-]+\.[a-zA-Z]{2,6})\s*aç", text_lower)
        
        if browser_match:
            url = browser_match.group(1)
            result["intent"] = "browser_open"
            result["parameters"] = {"url": url}
            result["matched_tool"] = "browser_open"
            result["explanation"] = f"Tarayıcıda {url} adresini açıyorum."
            return result

        # 3. Working workspace / environment preparation (Orchestration trigger)
        if "çalışma ortam" in text_lower or "ortamımı hazırla" in text_lower:
            result["intent"] = "workspace_setup"
            result["parameters"] = {}
            result["matched_tool"] = None  # Handled by orchestration planner
            result["explanation"] = "Çalışma ortamınızı hazırlamak için iş akışını başlatıyorum."
            return result

        # 4. System command
        system_match = re.search(r"komut\s*(?:çalıştır|yaz|yürüt)\s*:\s*(.*)", text_lower)
        if not system_match:
            system_match = re.search(r"terminalde\s*(.*)\s*(?:çalıştır|yaz)", text_lower)
        
        if system_match:
            cmd = system_match.group(1).strip()
            result["intent"] = "system_command"
            result["parameters"] = {"command": cmd}
            result["matched_tool"] = "system_command"
            result["explanation"] = f"Terminalde '{cmd}' komutunu çalıştırıyorum."
            return result

        # 5. File operation (read/write/list)
        # Read: "dosya oku [path]" or "[path] dosyasını oku"
        file_read_match = re.search(r"([^\s]+\.[a-zA-Z0-9]+)\s*dosyasını\s*oku", text_lower)
        if not file_read_match:
            file_read_match = re.search(r"dosya\s*oku\s*:\s*([^\s]+)", text_lower)
        
        if file_read_match:
            path = file_read_match.group(1).strip()
            result["intent"] = "file_operation"
            result["parameters"] = {"action": "read", "path": path}
            result["matched_tool"] = "file_operation"
            result["explanation"] = f"'{path}' dosyasını okuyorum."
            return result

        # Write: "dosyaya yaz [path] içerik: [content]"
        file_write_match = re.search(r"dosyaya\s*yaz\s*:\s*([^\s]+)\s*içerik\s*:\s*(.*)", text_lower)
        if file_write_match:
            path = file_write_match.group(1).strip()
            content = file_write_match.group(2).strip()
            result["intent"] = "file_operation"
            result["parameters"] = {"action": "write", "path": path, "content": content}
            result["matched_tool"] = "file_operation"
            result["explanation"] = f"'{path}' dosyasına içeriği yazıyorum."
            return result

        # List: "dizin listele [path]" or "[path] dizinini listele"
        dir_list_match = re.search(r"dizin\s*listele\s*:\s*([^\s]+)", text_lower)
        if dir_list_match:
            path = dir_list_match.group(1).strip()
            result["intent"] = "file_operation"
            result["parameters"] = {"action": "list", "path": path}
            result["matched_tool"] = "file_operation"
            result["explanation"] = f"'{path}' dizinini listeliyorum."
            return result

        # System info check
        if "sistem durum" in text_lower or "cpu" in text_lower or "ram" in text_lower:
            result["intent"] = "system_info"
            result["parameters"] = {}
            result["matched_tool"] = "system_command"
            # we will run a light task or fetch system stats
            result["parameters"] = {"command": "echo Sistem Durumu Kontrol Ediliyor"}
            result["explanation"] = "Sistem performans bilgilerini getiriyorum."
            return result

        return result

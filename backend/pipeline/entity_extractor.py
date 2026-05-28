import re
from typing import Dict, Any, Optional
from backend.core.logger import logger

def extract_path_from_text(text: str) -> Optional[str]:
    """
    Metin içerisinden dosya veya klasör yolunu (boşluklu yollar dahil) ayıklar.
    """
    # 1. Tırnak içine alınmış yolları ara
    quoted_match = re.search(r'[\'"]([a-zA-Z]:\\[^\'"]+|/[^\'"]+)[\'"]', text)
    if quoted_match:
        return quoted_match.group(1).strip()

    # 2. Windows sürücü harfi veya Unix mutlak yolu başlangıcını ara
    match = re.search(r'([a-zA-Z]:\\|/)', text)
    if not match:
        return None
        
    start_idx = match.start()
    path_part = text[start_idx:]
    
    # 3. Yolu sonlandıran tetikleyici kelimeleri temizle (örn. 'vscode', 'aç')
    clean_words = ["vscode", "aç", "göster", "sil", "projesini", "dosyasını", "klasörünü", "dosya", "klasör"]
    for word in clean_words:
        path_part = re.sub(rf'\b{word}\b.*$', '', path_part, flags=re.IGNORECASE)
        
    return path_part.strip('\'" \t\n\r')

class EntityExtractor:
    def extract_entities(self, text: str, intent: str) -> Dict[str, Any]:
        """
        Niyete göre metinden ilgili parametreleri/nesneleri çıkarır.
        """
        entities = {}
        
        if intent == "volume_control":
            # Action detection
            if any(w in text for w in ["kapat", "sessize al", "sessiz"]):
                entities["action"] = "mute"
            elif any(w in text for w in ["aç", "sesi aç", "unmute"]):
                entities["action"] = "unmute"
            elif any(w in text for w in ["ayarla", "yap", "yüzde"]):
                entities["action"] = "set"
            else:
                entities["action"] = "get"
                
            # Level detection (look for integers)
            numbers = re.findall(r"\d+", text)
            if numbers:
                entities["level"] = int(numbers[0])
                if entities["action"] == "get": # If user says "sesi 50 yap" but we didn't catch action
                    entities["action"] = "set"

        elif intent == "system_info":
            if "cpu" in text or "işlemci" in text:
                entities["query_type"] = "cpu"
            elif "ram" in text or "bellek" in text:
                entities["query_type"] = "memory"
            elif "disk" in text or "harddisk" in text:
                entities["query_type"] = "disk"
            else:
                entities["query_type"] = "all"

        elif intent == "browser_open":
            # Detect engine
            if "youtube" in text:
                entities["engine"] = "youtube"
            elif "github" in text:
                entities["engine"] = "github"
            else:
                entities["engine"] = "google"

            # Check if url exists
            url_match = re.search(r'(https?://[^\s]+|[a-zA-Z0-9.-]+\.[a-zA-Z]{2,6}(/[^\s]*)?)', text)
            if url_match and not any(w in text for w in ["google", "youtube", "github"]):
                entities["url"] = url_match.group(0)
            else:
                # Extract query (everything before/after trigger words)
                clean_words = ["google'da", "youtube'da", "github'da", "ara", "aç", "bul", "arama yap"]
                q = text
                for w in clean_words:
                    q = q.replace(w, "")
                entities["search_query"] = q.strip()

        elif intent == "file_management":
            if "indirilen" in text or "download" in text:
                entities["action"] = "latest_downloads"
            elif "sil" in text:
                entities["action"] = "delete"
                path = extract_path_from_text(text)
                if path:
                    entities["path"] = path
            elif "aç" in text or "göster" in text:
                entities["action"] = "open"
                path = extract_path_from_text(text)
                if path:
                    entities["path"] = path
            else:
                entities["action"] = "search"
                # Search query extraction (e.g. "pdf" from "pdf dosyalarını bul")
                words = text.split()
                if "dosya" in words:
                    idx = words.index("dosya")
                    if idx > 0:
                        entities["query"] = words[idx-1]
                else:
                    entities["query"] = text.replace("bul", "").replace("ara", "").strip()

        elif intent == "developer_control":
            if "çalıştır" in text or "komut" in text:
                entities["action"] = "run_command"
                # Extract command: look for patterns like 'npm run dev' or quote marks
                cmd_match = re.search(r'[\'"]([^\'"]+)[\'"]', text)
                if cmd_match:
                    entities["command"] = cmd_match.group(1)
                else:
                    # heuristic: take everything before 'komutunu çalıştır'
                    if "komutunu çalıştır" in text:
                        entities["command"] = text.split("komutunu çalıştır")[0].strip()
                    elif "çalıştır" in text:
                        entities["command"] = text.replace("çalıştır", "").strip()
            else:
                entities["action"] = "open_project"
                path = extract_path_from_text(text)
                if path:
                    entities["project_path"] = path

        logger.info(f"Nesne/Parametre çıkarma tamamlandı: {entities}")
        return entities

entity_extractor = EntityExtractor()

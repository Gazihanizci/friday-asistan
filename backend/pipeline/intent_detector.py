from typing import Dict, Any, Tuple
from backend.core.logger import logger

class IntentDetector:
    def __init__(self):
        # Turkish keyword triggers mapped to tools
        self.rules = [
            # Volume control rules
            (["ses", "volume", "hoparlör", "sessiz"], "volume_control"),
            # System info rules
            (["sistem", "cpu", "ram", "bellek", "disk", "işlemci", "kaynaklar"], "system_info"),
            # Browser rules
            (["google", "youtube", "github", "tarayıcı", "web", "internet", "ara", "url", "site"], "browser_open"),
            # File tools rules
            (["dosya", "klasör", "indirilen", "download", "pdf", "sil"], "file_management"),
            # Developer tools rules
            (["kod", "proje", "vscode", "terminal", "komut", "çalıştır", "npm", "git"], "developer_control")
        ]

    def detect_intent(self, cleaned_text: str) -> Tuple[str, float]:
        """
        Temizlenmiş komut metninden niyeti (intent) algılar.
        (Niyet, Güven Skoru) döner.
        """
        # 1. Check for workflow matching first (e.g. "çalışma ortamımı hazırla")
        if "çalışma ortamı" in cleaned_text or "ortamımı hazırla" in cleaned_text:
            return "workflow_trigger", 1.0

        # 2. Check for keyword rules
        best_intent = "unknown"
        best_score = 0.0

        for keywords, intent in self.rules:
            matches = sum(1 for kw in keywords if kw in cleaned_text)
            if matches > 0:
                # Calculate simple score
                score = matches / len(keywords)
                # Boost if exact match or high match ratio
                boosted_score = 0.5 + (score * 0.5)
                if boosted_score > best_score:
                    best_score = boosted_score
                    best_intent = intent

        # If no keywords match, fall back to LLM intent interface (placeholder)
        if best_intent == "unknown":
            logger.info(f"Niyet anlaşılamadı. Varsayılan niyet atanıyor: unknown. Metin: {cleaned_text}")
            return "unknown", 0.0

        logger.info(f"Niyet tespit edildi: {best_intent} (Güven: {best_score:.2f})")
        return best_intent, best_score

intent_detector = IntentDetector()

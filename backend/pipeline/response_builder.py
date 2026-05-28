from typing import Dict, Any
from backend.core.logger import logger

class ResponseBuilder:
    def build_response(self, intent: str, tool_result: Dict[str, Any]) -> str:
        """
        Araç çalışma sonucuna göre kullanıcıya dönecek Türkçe cevabı biçimlendirir.
        """
        if not tool_result:
            return "İşlem sonucu alınamadı. Lütfen tekrar deneyin."

        success = tool_result.get("success", False)
        message = tool_result.get("message", "")
        
        if success:
            return message
        else:
            return f"Üzgünüm, işlemi gerçekleştirirken bir sorun oluştu. Detay: {message}"

    def build_unknown_response(self, text: str) -> str:
        return f"Ne demek istediğinizi tam anlayamadım: '{text}'. 'sesi 50 yap', 'sistem durumu', 'google'da ara' veya 'çalışma ortamımı hazırla' gibi komutlar verebilirsiniz."

    def build_security_block_response(self, details: str) -> str:
        return f"Güvenlik nedeniyle bu işlem engellendi: {details}"

response_builder = ResponseBuilder()

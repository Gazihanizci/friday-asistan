import httpx
import json
from typing import Dict, Any, List
from backend.ai.base import BaseAIProvider
from backend.core.config import settings
from backend.core.logger import logger

class OllamaAIProvider(BaseAIProvider):
    def __init__(self):
        self.api_url = f"{settings.ai_api_url}/api/generate"
        self.model = settings.ai_model

    async def generate(self, prompt: str, system_prompt: str = None) -> str:
        logger.info(f"Ollama üretimi başlatılıyor (Model: {self.model})")
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": settings.ai_temperature
            }
        }
        if system_prompt:
            payload["system"] = system_prompt

        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(self.api_url, json=payload)
                if response.status_code == 200:
                    data = response.json()
                    return data.get("response", "").strip()
                else:
                    logger.error(f"Ollama hata döndürdü (Kod: {response.status_code}): {response.text}")
                    return f"Hata: Ollama servisinden yanıt alınamadı (Kod: {response.status_code})."
        except Exception as e:
            logger.error(f"Ollama bağlantı hatası: {e}")
            return f"Hata: Ollama servisine bağlanılamadı: {e}"

    async def analyze_command(self, text: str, tools_schema: List[dict]) -> Dict[str, Any]:
        logger.info(f"Ollama komut analizi (Model: {self.model}). Girdi: {text}")
        
        system_prompt = (
            "Sen bir masaüstü asistanı komut yönlendiricisisin.\n"
            "Kullanıcının Türkçe olarak verdiği komutu analiz edip, sistemde bulunan araçlar (tools) ile eşleştirmen gerekir.\n"
            "Yalnızca geçerli bir JSON objesi döndürmelisin. JSON dışında hiçbir açıklama veya metin yazma.\n\n"
            "KULLANILABİLİR ARAÇLARIN ŞEMASI:\n"
            f"{json.dumps(tools_schema, ensure_ascii=False, indent=2)}\n\n"
            "JSON FORMAT ŞABLONU:\n"
            "{\n"
            '  "intent": "aracın_adı_veya_eylem",\n'
            '  "parameters": { ... parametre anahtar ve değerleri ... },\n'
            '  "matched_tool": "eşleşen_aracın_adı_veya_null",\n'
            '  "explanation": "Kullanıcıya yapılacak işlemi açıklayan Türkçe bir cümle"\n'
            "}\n\n"
            "Eğer kullanıcı komutu mevcut araçlarla eşleşmiyorsa, 'intent' değerini 'chat' yap, "
            "'matched_tool' değerini null yap ve 'explanation' kısmında kullanıcıya cevap ver."
        )

        try:
            raw_response = await self.generate(prompt=text, system_prompt=system_prompt)
            # Try to extract JSON if LLM returned extra text
            cleaned_response = raw_response.strip()
            if "```json" in cleaned_response:
                cleaned_response = cleaned_response.split("```json")[1].split("```")[0].strip()
            elif "```" in cleaned_response:
                cleaned_response = cleaned_response.split("```")[1].split("```")[0].strip()
                
            # If start of JSON is nested somewhere
            if not cleaned_response.startswith("{") and "{" in cleaned_response:
                cleaned_response = cleaned_response[cleaned_response.find("{"):]
            if not cleaned_response.endswith("}") and "}" in cleaned_response:
                cleaned_response = cleaned_response[:cleaned_response.rfind("}")+1]

            parsed = json.loads(cleaned_response)
            logger.info(f"Ollama analizi başarılı: {parsed}")
            return parsed
        except Exception as e:
            logger.error(f"Ollama analizi ayrıştırılamadı. Ham yanıt: {raw_response}. Hata: {e}")
            # Fallback to local mock parser if Ollama fails or responds incorrectly
            from backend.ai.mock import MockAIProvider
            logger.info("Ollama hatası nedeniyle MockAIProvider analizine geçiliyor.")
            return await MockAIProvider().analyze_command(text, tools_schema)

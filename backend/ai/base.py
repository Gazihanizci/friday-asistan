from abc import ABC, abstractmethod
from typing import Dict, Any, List

class BaseAIProvider(ABC):
    @abstractmethod
    async def generate(self, prompt: str, system_prompt: str = None) -> str:
        """
        Doğal dil yanıtı üretir.
        """
        pass

    @abstractmethod
    async def analyze_command(self, text: str, tools_schema: List[dict]) -> Dict[str, Any]:
        """
        Kullanıcı girdisini analiz eder; niyet (intent), parametreler (entities) 
        ve eşleşen araçları (matched_tool) JSON formatında döner.
        """
        pass

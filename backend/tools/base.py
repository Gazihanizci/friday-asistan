from abc import ABC, abstractmethod
from typing import Dict, Any

class BaseTool(ABC):
    def __init__(self, name: str, description: str, permission_level: str = "LOW"):
        self.name = name
        self.description = description
        self.permission_level = permission_level  # LOW, MEDIUM, HIGH

    @abstractmethod
    def get_schema(self) -> Dict[str, Any]:
        """
        Aracın JSON Schema formatında parametre yapısını döner.
        """
        pass

    @abstractmethod
    async def execute(self, **kwargs) -> Dict[str, Any]:
        """
        Aracı çalıştırır ve bir sonuç sözlüğü döner.
        """
        pass

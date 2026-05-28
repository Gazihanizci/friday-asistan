from typing import Dict, List, Optional
from backend.tools.base import BaseTool
from backend.core.logger import logger

class ToolRegistry:
    def __init__(self):
        self._tools: Dict[str, BaseTool] = {}

    def register(self, tool: BaseTool):
        if tool.name in self._tools:
            logger.warning(f"Araç zaten kayıtlı: {tool.name}. Üzerine yazılıyor.")
        self._tools[tool.name] = tool
        logger.info(f"Araç başarıyla kaydedildi: {tool.name} (Yetki: {tool.permission_level})")

    def get_tool(self, name: str) -> Optional[BaseTool]:
        return self._tools.get(name)

    def list_tools(self) -> List[BaseTool]:
        return list(self._tools.values())

    def get_schemas(self) -> List[dict]:
        return [
            {
                "name": tool.name,
                "description": tool.description,
                "permission_level": tool.permission_level,
                "schema": tool.get_schema()
            }
            for tool in self._tools.values()
        ]

    async def execute_tool(self, name: str, **kwargs) -> dict:
        tool = self.get_tool(name)
        if not tool:
            raise ValueError(f"Araç bulunamadı: {name}")
        
        logger.info(f"Araç çalıştırılıyor: {name} parametreler: {kwargs}")
        try:
            result = await tool.execute(**kwargs)
            logger.info(f"Araç çalıştırılması başarılı: {name}")
            return result
        except Exception as e:
            logger.error(f"Araç çalıştırılırken hata oluştu ({name}): {e}")
            return {"success": False, "error": str(e)}

tool_registry = ToolRegistry()

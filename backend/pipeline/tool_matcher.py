from typing import Dict, Any, Optional
from backend.tools.base import BaseTool
from backend.tools.registry import tool_registry
from backend.core.logger import logger

class ToolMatcher:
    def match_tool(self, intent: str) -> Optional[BaseTool]:
        """
        Niyete uygun düşen araç örneğini bulur.
        """
        # Map intents to registered tool names
        intent_to_tool_name = {
            "volume_control": "volume_set",
            "system_info": "system_command",
            "browser_open": "browser_open",
            "file_management": "file_operation",
            "developer_control": "developer_control"
        }

        tool_name = intent_to_tool_name.get(intent)
        if not tool_name:
            logger.warning(f"Niyete uygun kayıtlı araç bulunamadı: {intent}")
            return None

        tool = tool_registry.get_tool(tool_name)
        if tool:
            logger.info(f"Niyet '{intent}' için '{tool_name}' aracı eşleştirildi.")
        return tool

tool_matcher = ToolMatcher()

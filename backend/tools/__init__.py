from backend.tools.registry import tool_registry
from backend.tools.browser_tool import BrowserTool
from backend.tools.volume_tool import VolumeTool
from backend.tools.system_tool import SystemTool
from backend.tools.file_tool import FileTool

# Register tools
tool_registry.register(BrowserTool())
tool_registry.register(VolumeTool())
tool_registry.register(SystemTool())
tool_registry.register(FileTool())

__all__ = ["tool_registry"]

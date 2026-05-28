import webbrowser
from typing import Dict, Any
from backend.tools.base import BaseTool

class BrowserTool(BaseTool):
    def __init__(self):
        super().__init__(
            name="browser_open",
            description="Varsayılan tarayıcıda belirtilen URL'yi açar.",
            permission_level="LOW"
        )

    def get_schema(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "url": {
                    "type": "string",
                    "description": "Açılacak web sayfasının tam adresi (örn. https://github.com)"
                }
            },
            "required": ["url"]
        }

    async def execute(self, **kwargs) -> Dict[str, Any]:
        url = kwargs.get("url")
        if not url:
            search_query = kwargs.get("search_query")
            engine = kwargs.get("engine", "google")
            if search_query:
                import urllib.parse
                query_encoded = urllib.parse.quote(search_query)
                if engine == "youtube":
                    url = f"https://www.youtube.com/results?search_query={query_encoded}"
                elif engine == "github":
                    url = f"https://github.com/search?q={query_encoded}"
                else:
                    url = f"https://www.google.com/search?q={query_encoded}"
            else:
                return {"success": False, "error": "URL veya arama sorgusu parametresi eksik."}
        
        # Ensure it has protocol
        if not url.startswith(("http://", "https://")):
            url = "https://" + url

        try:
            webbrowser.open(url)
            return {"success": True, "message": f"Tarayıcıda açıldı: {url}"}
        except Exception as e:
            return {"success": False, "error": str(e)}

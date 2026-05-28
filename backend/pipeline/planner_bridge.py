from typing import Dict, Any, Callable, Awaitable, Optional
from backend.orchestration.planner import planner
from backend.orchestration.executor import task_executor
from backend.orchestration.task_graph import TaskGraph
from backend.core.logger import logger

class PlannerBridge:
    async def run_planned_workflow(self, trigger_text: str, status_callback: Callable[[Dict[str, Any]], Awaitable[None]]) -> Optional[Dict[str, Any]]:
        """
        Kayıtlı bir iş akışını tetikler ve çalıştırır.
        """
        logger.info(f"İş akışı köprüsü tetikleniyor. Tetikleyici: {trigger_text}")
        
        # Build TaskGraph
        graph = planner.plan_workflow(trigger_text)
        if not graph:
            logger.warning(f"'{trigger_text}' için planlanmış iş akışı oluşturulamadı.")
            return None
            
        # Execute TaskGraph
        result = await task_executor.execute_graph(graph, status_callback)
        return result

planner_bridge = PlannerBridge()

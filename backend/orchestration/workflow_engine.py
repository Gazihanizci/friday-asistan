from typing import Dict, Any, Callable, Awaitable
from backend.orchestration.task_graph import TaskGraph
from backend.orchestration.executor import task_executor
from backend.core.logger import logger

class WorkflowEngine:
    async def run_workflow(self, graph: TaskGraph, status_callback: Callable[[Dict[str, Any]], Awaitable[None]]) -> Dict[str, Any]:
        """
        Kaydedilmiş bir iş akışını (TaskGraph) yürütür.
        """
        logger.info("İş akışı motoru başlatılıyor...")
        result = await task_executor.execute_graph(graph, status_callback)
        return result

workflow_engine = WorkflowEngine()

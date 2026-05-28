import json
import asyncio
from typing import Dict, Any, List, Callable, Optional, Awaitable
from backend.database.session import SessionLocal
from backend.database.models import WorkflowRule
from backend.tools.registry import tool_registry
from backend.orchestration.task_graph import TaskGraph, TaskNode
from backend.core.logger import logger

class TaskExecutor:
    async def execute_graph(
        self, 
        graph: TaskGraph, 
        status_callback: Optional[Callable[[Dict[str, Any]], Awaitable[None]]] = None
    ) -> Dict[str, Any]:
        """
        TaskGraph içindeki düğümleri bağımlılık sırasına göre yürütür.
        """
        logger.info("Görev grafiği (TaskGraph) yürütülüyor...")
        executed_details = []
        success = True

        while not graph.is_complete():
            resolvable = graph.get_resolvable_nodes()
            if not resolvable:
                logger.error("Döngüsel bağımlılık veya çözülemeyen düğüm oluştu!")
                success = False
                break

            for node in resolvable:
                node.status = "executing"
                logger.info(f"Yürütülüyor: {node.description}")

                # Send status update callback if provided
                if status_callback:
                    try:
                        await status_callback({
                            "type": "node_start",
                            "node_id": node.id,
                            "description": node.description
                        })
                    except Exception as cb_err:
                        logger.error(f"Status callback hatası: {cb_err}")

                action_to_run = node.action
                # Check for custom system_info mapper or custom workflow tools
                if action_to_run == "system_info":
                    action_to_run = "system_command"
                    node.params = {"command": "echo CPU/Bellek durum kontrolü simülasyonu"}

                try:
                    # Resolve tools from registry
                    tool = tool_registry.get_tool(action_to_run)
                    if tool:
                        result = await tool_registry.execute_tool(action_to_run, **node.params)
                        if result.get("success"):
                            node.status = "success"
                            logger.info(f"Başarılı: {node.description}")
                        else:
                            node.status = "failed"
                            logger.error(f"Başarısız: {node.description}. Hata: {result.get('error') or result.get('message')}")
                            success = False

                        executed_details.append({
                            "description": node.description,
                            "status": node.status,
                            "result": result
                        })
                    else:
                        node.status = "failed"
                        err_msg = f"Araç bulunamadı: {action_to_run}"
                        logger.error(err_msg)
                        success = False
                        executed_details.append({
                            "description": node.description,
                            "status": "failed",
                            "result": {"success": False, "error": err_msg}
                        })
                except Exception as e:
                    node.status = "failed"
                    logger.error(f"Yürütme hatası: {node.description}. Hata: {e}")
                    success = False
                    executed_details.append({
                        "description": node.description,
                        "status": "failed",
                        "result": {"success": False, "error": str(e)}
                    })

                # Send status update callback if provided
                if status_callback:
                    try:
                        await status_callback({
                            "type": "node_complete",
                            "node_id": node.id,
                            "status": node.status,
                            "description": node.description
                        })
                    except Exception as cb_err:
                        logger.error(f"Status callback hatası: {cb_err}")

                # A small delay between steps
                await asyncio.sleep(0.5)

        status_msg = "tamamlandı" if success else "kısmen başarısız oldu veya durduruldu"
        message = f"Görev grafiği yürütülmesi {status_msg}."
        logger.info(message)

        return {
            "success": success,
            "message": message,
            "details": executed_details
        }

class WorkflowExecutor:
    async def execute_workflow_by_trigger(self, trigger_text: str) -> Dict[str, Any]:
        """
        Tetikleyici metne göre veritabanından iş akışını bulur ve çalıştırır.
        """
        logger.info(f"İş akışı aranıyor: '{trigger_text}'")
        db = SessionLocal()
        try:
            workflow = db.query(WorkflowRule).filter(
                WorkflowRule.trigger_text == trigger_text.lower().strip(),
                WorkflowRule.is_active == True
            ).first()

            if not workflow:
                logger.warning(f"Aktif iş akışı bulunamadı: '{trigger_text}'")
                return {"success": False, "message": f"'{trigger_text}' tetikleyicisine ait aktif bir iş akışı bulunamadı."}

            logger.info(f"İş akışı bulundu: '{workflow.name}'. Adımlar ayrıştırılıyor...")
            steps = json.loads(workflow.steps_json)
            
            return await self.execute_steps(workflow.name, steps)
        except Exception as e:
            logger.error(f"İş akışı yürütülürken hata: {e}")
            return {"success": False, "message": f"İş akışı yürütülemedi: {e}"}
        finally:
            db.close()

    async def execute_steps(self, workflow_name: str, steps: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Verilen adımları sırayla (veya bağımlılığa göre) yürütür.
        """
        graph = TaskGraph()
        
        # Build TaskGraph
        for i, step in enumerate(steps):
            node_id = f"step_{i}"
            action = step.get("action")
            description = step.get("description", f"Adım {i}: {action}")
            
            # Extract parameters (excluding action/description)
            params = {k: v for k, v in step.items() if k not in ("action", "description")}
            
            node = TaskNode(id=node_id, action=action, params=params, description=description)
            graph.add_node(node)
            
            # Make sequential dependencies by default
            if i > 0:
                graph.add_dependency(node_id, f"step_{i-1}")

        logger.info(f"'{workflow_name}' iş akışı için {len(steps)} adımlı TaskGraph oluşturuldu.")
        
        res = await task_executor.execute_graph(graph)
        
        return {
            "success": res["success"],
            "message": f"'{workflow_name}' iş akışı {'tamamlandı' if res['success'] else 'kısmen başarısız oldu veya durduruldu'}.",
            "details": res["details"]
        }

task_executor = TaskExecutor()
workflow_executor = WorkflowExecutor()

import json
from typing import Dict, Any, Optional
from backend.orchestration.task_graph import TaskGraph, TaskNode
from backend.database.session import SessionLocal
from backend.database.models import WorkflowRule
from backend.core.logger import logger

class Planner:
    def plan_workflow(self, trigger_text: str) -> Optional[TaskGraph]:
        """
        Kullanıcı komutuna eşleşen bir kayıtlı iş akışı (workflow) olup olmadığını 
        kontrol eder ve varsa bir TaskGraph oluşturur.
        """
        db = SessionLocal()
        try:
            # Query active workflow rules matching the trigger text
            rule = db.query(WorkflowRule).filter(
                WorkflowRule.is_active == True,
                WorkflowRule.trigger_text == trigger_text.lower().strip()
            ).first()

            if not rule:
                return None

            logger.info(f"Eşleşen iş akışı kuralı bulundu: {rule.name}")
            
            # Build TaskGraph from steps_json
            steps = json.loads(rule.steps_json)
            graph = TaskGraph()
            
            prev_node_id = None
            for idx, step in enumerate(steps):
                node_id = f"step_{idx}_{step['action']}"
                tool_name = self._map_action_to_tool(step['action'])
                
                # Extract params depending on action
                params = self._extract_params_for_action(step)
                
                node = TaskNode(
                    id=node_id,
                    action=tool_name,
                    params=params,
                    description=step.get("description", f"{tool_name} eylemi")
                )
                graph.add_node(node)
                
                # Chain sequentially by default for safety in this skeleton version
                if prev_node_id:
                    graph.add_dependency(node_id, prev_node_id)
                prev_node_id = node_id
                
            return graph
            
        except Exception as e:
            logger.error(f"İş akışı planı oluşturulurken hata: {e}")
            return None
        finally:
            db.close()

    def _map_action_to_tool(self, action: str) -> str:
        mapping = {
            "browser_open": "browser_open",
            "volume_set": "volume_control",
            "system_info": "system_info",
            "file_search": "file_management",
            "dev_open_project": "developer_control",
            "dev_run_command": "developer_control"
        }
        return mapping.get(action, "unknown")

    def _extract_params_for_action(self, step: Dict[str, Any]) -> Dict[str, Any]:
        action = step["action"]
        params = {}
        if action == "browser_open":
            params["url"] = step.get("url")
        elif action == "volume_set":
            params["action"] = "set"
            params["level"] = step.get("level", 50)
        elif action == "system_info":
            params["query_type"] = "all"
        elif action == "file_search":
            params["action"] = "search"
            params["query"] = step.get("query", "*")
        elif action == "dev_open_project":
            params["action"] = "open_project"
            params["project_path"] = step.get("project_path")
        elif action == "dev_run_command":
            params["action"] = "run_command"
            params["command"] = step.get("command")
            
        return params

planner = Planner()

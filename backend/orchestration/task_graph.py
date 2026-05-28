from typing import Dict, List, Set, Any

class TaskNode:
    def __init__(self, id: str, action: str, params: Dict[str, Any], description: str = ""):
        self.id = id
        self.action = action
        self.params = params
        self.description = description
        self.dependencies: Set[str] = set() # Dependent on these node IDs
        self.status = "pending" # pending, executing, success, failed

class TaskGraph:
    def __init__(self):
        self.nodes: Dict[str, TaskNode] = {}

    def add_node(self, node: TaskNode):
        self.nodes[node.id] = node

    def add_dependency(self, from_id: str, to_id: str):
        """
        from_id depends on to_id (to_id must run first)
        """
        if from_id in self.nodes and to_id in self.nodes:
            self.nodes[from_id].dependencies.add(to_id)

    def get_resolvable_nodes(self) -> List[TaskNode]:
        """
        Bağımlılıkları tamamlanmış (başarılı olmuş) ve çalışmaya hazır düğümleri döner.
        """
        resolvable = []
        for node in self.nodes.values():
            if node.status != "pending":
                continue
            
            # Check if all dependencies are success
            deps_satisfied = True
            for dep_id in node.dependencies:
                dep_node = self.nodes.get(dep_id)
                if not dep_node or dep_node.status != "success":
                    deps_satisfied = False
                    break
            
            if deps_satisfied:
                resolvable.append(node)
        return resolvable

    def is_complete(self) -> bool:
        return all(node.status in ("success", "failed") for node in self.nodes.values())

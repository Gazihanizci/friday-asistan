from typing import List
from backend.orchestration.task_graph import TaskGraph, TaskNode
from backend.core.logger import logger

def resolve_execution_order(graph: TaskGraph) -> List[TaskNode]:
    """
    Kahn algoritması kullanarak bağımlılık grafını topolojik olarak sıralar.
    Çevrimsel (cyclic) bağımlılık tespiti yapar.
    """
    # Create in-degree map and adjacency list
    in_degree = {nid: 0 for nid in graph.nodes}
    adj = {nid: [] for nid in graph.nodes}
    
    for node in graph.nodes.values():
        for dep_id in node.dependencies:
            if dep_id in adj:
                adj[dep_id].append(node.node_id)
                in_degree[node.node_id] += 1
            else:
                logger.error(f"Eksik bağımlılık düğümü: {dep_id}")
                
    # Queue for nodes with in-degree 0
    queue = [nid for nid, deg in in_degree.items() if deg == 0]
    order = []
    
    while queue:
        # Simple pop (FIFO)
        curr_id = queue.pop(0)
        order.append(graph.nodes[curr_id])
        
        for neighbor in adj[curr_id]:
            in_degree[neighbor] -= 1
            if in_degree[neighbor] == 0:
                queue.append(neighbor)
                
    if len(order) != len(graph.nodes):
        logger.error("Graf içerisinde çevrimsel (cyclic) bağımlılık tespit edildi!")
        raise ValueError("Görevler arasında dairesel bağımlılık var, sıralanamadı.")
        
    return order

from .graph import Graph, Node

def topological_sort(graph: Graph) -> list[Node]:
    """
    Topologically sorts a graph
    
    Parameters:
    -----------
    graph : Graph
        A graph as defined in 'graph.py'.
        Must satisfy assumptions defined in the Graph class 

    Returns:
    --------
    sorted_nodes : list[Node]
        A topologically sorted list of the nodes of the graph
    
    Raises:
    ------
    ValueError
        If the graph contains cycles

    """
    in_degree = {node_id: 0 for node_id in graph.nodes}

    for _, consumers in graph.connection_consumers.items():
        for node_id, _ in consumers:
            in_degree[node_id] += 1

    queue = [graph.nodes[nid] for nid, degree in in_degree.items() if degree == 0]
    sorted_nodes = []

    while queue:
        node = queue.pop(0)
        sorted_nodes.append(node)

        for connection in node.outputs.values():
            for consumer_id, _ in graph.connection_consumers.get(connection, []):
                in_degree[consumer_id] -= 1
                if in_degree[consumer_id] == 0:
                    queue.append(graph.nodes[consumer_id])
    
    if len(sorted_nodes) != len(graph.nodes):
        raise ValueError("Graph has at least one cycle (not a DAG)")
    
    return sorted_nodes
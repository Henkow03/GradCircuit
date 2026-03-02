from graph_representation import Graph
from verilog_import import yosys_keys

def get_inputs(graph: Graph):
    """
    Returns all input nodes of the graph
    
    Parameters:
    -----------
    graph : Graph
        A graph as defined in 'graph.py'.

    Returns:
    --------
    inputs : list[Node]
        A list of all input nodes of the graph
    """
    inputs = []
    for node in graph.nodes.values():
        if (node.node_type == yosys_keys.INPUT):
            inputs.append(node)
    return inputs

def get_outputs(graph: Graph):
    """
    Returns all output nodes of the graph
    
    Parameters:
    -----------
    graph : Graph
        A graph as defined in 'graph.py'.

    Returns:
    --------
    outputs : list[Node]
        A list of all output nodes of the graph
    """
    outputs = []
    for node in graph.nodes.values():
        if (node.node_type == yosys_keys.OUTPUT):
            outputs.append(node)
    return outputs

def get_input_names(graph: Graph):
    """
    Returns the names of all input nodes
    
    Parameters:
    -----------
    graph : Graph
        A graph as defined in 'graph.py'.

    Returns:
    --------
    names : list[str]
        A list of the name of all input nodes of the graph
    """
    nodes = get_inputs(graph)
    names = []

    for node in nodes:
        names.append(node.name)

    return names

def get_output_names(graph: Graph):
    """
    Returns the names of all output nodes
    
    Parameters:
    -----------
    graph : Graph
        A graph as defined in 'graph.py'.

    Returns:
    --------
    names : list[str]
        A list of the names of all output nodes of the graph
    """
    nodes = get_outputs(graph)
    names = []

    for node in nodes:
        names.append(node.name)

    return names
import json
from graph_representation import Graph, Node
from .yosys_keys import MODULES, PORTS, CELLS, DIRECTION, BITS, IN, OUT, INPUT, OUTPUT, TYPE, PORT_DIRECTIONS, CONNECTIONS


def parse_json(path: str):
    """
    Parses a JSON-file of a netlist and turns it into a graph representation

    The JSON-file is assumed to have the format as provided from yosys when it transforms a verilog file into json

    Parameters:
    ----------
    path : str
        The location of the JSON-file
    
    Returns:
    --------
    graph : Graph
        A graph representation of the netlist in the JSON


    """
    data = _load_json(path)
    graph = _create_graph(data)

    return graph
            


def _load_json(path: str):
    with open(path, "r") as file:
        return json.load(file)


def _create_graph(data):
    module = next(iter(data[MODULES].values()))
    
    ports = module[PORTS]
    cells = module[CELLS]

    graph = Graph()

    _get_port_nodes(ports, graph)

    _get_cell_nodes(cells, graph)

    return graph


def _get_port_nodes(ports: dict, graph: Graph):
    """
    Adds all ports as Input and Output Nodes to the graph.
    
    Parameters:
    -----------
    ports : dict
        The ports of the netlist from Yosys JSON format.
    graph : Graph
        The graph the port-nodes will be added.
    """
    for port_name, port in ports.items():
        port_node = Node(
            id = graph.new_node_id(),
            name = port_name,
            node_type = port[DIRECTION],
            inputs = {},
            outputs = {}
        )
        graph.nodes[port_node.id] = port_node

        if (port[DIRECTION] == INPUT):
            for bit in port[BITS]:
                port_node.outputs[OUT] = bit
        if (port[DIRECTION] == OUTPUT):
            for bit in port[BITS]:
                port_node.inputs[IN] = bit
                graph.add_consumer(bit, port_node.id, IN)


def _get_cell_nodes(cells: dict, graph: Graph):
    """
    Adds cells as nodes to the graph.
    
    Parameters:
    -----------
    cells : dict
        The cells of the netlist from the Yosys JSON format.
    graph : Graph
        The graph object the nodes will be added to.

    """

    for cell_name, cell in cells.items():
        gate_node = Node(
            id = graph.new_node_id(),
            name = cell_name,
            node_type = cell[TYPE],
            inputs = {},
            outputs = {}
        )
        graph.nodes[gate_node.id] = gate_node

        gate_directions = cell[PORT_DIRECTIONS].copy()
    
        for pin, bits in cell[CONNECTIONS].items():
            pin_direction = gate_directions[pin]
            if (pin_direction == INPUT):
                for bit in bits:
                    gate_node.inputs[pin] = bit
                    graph.add_consumer(bit, gate_node.id, pin)
        
            if (pin_direction == OUTPUT):
                for bit in bits:
                    gate_node.outputs[pin] = bit

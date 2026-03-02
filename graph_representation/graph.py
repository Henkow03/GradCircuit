from dataclasses import dataclass

Connection = int
"""A unique identifier which represents a connection/wire used to connect gates"""

Port = tuple[int, str] 
""" A port represents a concrete port of a node.

The expected format is (node_id, port_name)

A port is an input or output of a node
"""

ConnectedConsumers = dict[Connection, list[Port]]
""" Maps a connection to a list of all consumer-ports of this connection """

@dataclass
class Node:
    """
    Represents a logic element of a netlist such as gates or input/output for further processing

    Attributes:
    - id: Unique node identifier
    - name: Node name from original netlist. (Also expected to be unique)
    - node_type: Type of node
    - inputs: represents all input ports of this node as mapping from port name to corresponding connection ID
    - outputs: represents all output ports of this node as mapping from port name to corresponding connection ID

    """
    id: int
    name: str
    node_type: str  
    inputs: dict[str, Connection]
    outputs: dict[str, Connection]


class Graph:
    """
    Saves all necessary information about the netlist as a graph of nodes and connections

    nodes: A mapping from node id to node of the graph nodes
    connection_consumers: A mapping between connection ID and all ports that are consumers of this connection

    Assumptions for correct usage:
    - The graph is DAG
    - Every connection has one and only one producer
    - Nodes should be added with unique IDs (via new_node_id)
    """

    def __init__(self):
        self.nodes : dict[int, Node] = {}
        self.connection_consumers : ConnectedConsumers = {}
        self._next_node_id = 0

    def add_consumer(self, connection: Connection, node_id: int, port_name: str) -> bool:
        """
        Register a port of a node as a consumer of a connection.

        Returns True if successfully added, False if any condition is not met:
        - Node must exist in the graph.
        - Node must have the specified input port.
        - Port must be connected to the given connection.
        """
        node = self.nodes.get(node_id)
        if node is None:
            return False
        
        if port_name not in node.inputs:
            return False
        
        if node.inputs[port_name] != connection:
            return False

        self.connection_consumers.setdefault(connection, []).append((node_id, port_name))
        return True
    
    def new_node_id(self):
        node_id = self._next_node_id
        self._next_node_id += 1
        return node_id





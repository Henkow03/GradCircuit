"""
This module builds executable functions from a topologically sorted graph representation of a digital circuit.

It supports the generation of two function types:
- numerical evaluation using continuos relaxation functions on PyTorch tensors
- symbolic representation of relaxation functions on input strings as variable names

The gate types used in the graph representation are assumed to match those defined in 'gates.py'
The used graph structure is provided by the 'graph_representation' module

"""

import torch
from .gates import AND, NOT, XOR, OR, INPUT, OUTPUT
from graph_representation import Node


def build_forward(nodes: list[Node]):
    """
    Builds a numerical function from the sorted graph of a circuit
    
    Parameters:
    -----------
    nodes : list[Node]
        Topologically sorted list of graph nodes.

    Returns:
    --------
    forward : dict[str, torch.Tensor] -> dict[str,torch.Tensor]
        A function turning a dict of the inputs into a dict of the outputs
        The keys of the input dictionary must match with the names of the input nodes of the original graph 
        The keys of the output dictionary match with the names of the output nodes of the original graph

    """
    def forward(inputs: dict[str, torch.Tensor]):
        values: dict[int, torch.Tensor] = {}
        outputs : dict[str, torch.Tensor] = {}


        return _forward_core(nodes, inputs, values, outputs, relaxation_functions)        
    
    return forward

def build_forward_string(nodes: list[Node]):
    """
    Builds a symbolic string representation of the output function of 'build_forward' as a mathematical expression.
    
    Parameters:
    -----------
    nodes : list[Node]
        Topologically sorted list of graph nodes.

    Returns:
    --------
    forward
        A function turning a dict[str, str] into outputs of type dict[str,str]
        The keys of the input dictionary must match with the names of the input nodes of the original graph 
        The keys of the output dictionary match with the names of the output nodes of the original graph

    """
    def forward(inputs: dict[str, str]):
        values: dict[int, str] = {}
        outputs : dict[str, str] = {}


        return _forward_core(nodes, inputs, values, outputs, relaxations_string)        
    
    return forward

def build_forward_steps(nodes: list[Node]):
    """
    Builds a symbolic representation of the execution list.
    """
    def forward(inputs: dict[str, str]):
        values: dict[int, str] = {}
        executions : dict[str, str] = {}

        for node in nodes:
            if (node.node_type == INPUT):
                (conn,) = node.outputs.values()
                values[conn] = inputs[node.name]
                executions[f"C_{conn}"] = inputs[node.name]
                
            elif (node.node_type in relaxations_string.keys()):
                ins = [f"C_{c}" for c in node.inputs.values()]
                outs = relaxations_string[node.node_type](ins)

                for out_conn, value in zip(node.outputs.values(), outs, strict = True):
                    values[out_conn] = value
                    executions[f"C_{out_conn}"] = value

            elif (node.node_type == OUTPUT):
                (conn,) = node.inputs.values()
                executions[node.name] = f"C_{conn}"
                
            else:
                raise ValueError(f"{node.node_type} is not a valid node type")

        return executions
    return forward
            

            

def _forward_core(nodes: list[Node], inputs, values, outputs, relaxations):
    """
    Core forward propagation for function generation.

    This function iterates over topologically sorted list of nodes. The output of each node is calculated with the 
    corresponding provided relaxation function. All results are stored in a dict and used as inputs when necessary. The topological order 
    is necessary to assure that all inputs are calculated in time. 
    
    Parameters:
    -----------
    nodes : list[Node]
        Topologically sorted graph nodes.
    inputs : dict[str, Any]
        Mapping from input node names to initial values.
    values : dict[int, Any]
        Internal mapping of connection ids and calculated values.
    outputs : dict[str, Any]
        Mapping from output node names to final calculated values.
    relaxations : dict[str, callable]
        Mapping from gate identifiers to gate relaxation functions.

    Raises:
    -------
    ValueError:
        If the node_type has no relaxation function defined in relaxations

    """
    for node in nodes:
        if (node.node_type == INPUT):
            (conn,) = node.outputs.values()
            values[conn] = inputs[node.name]
            
        elif (node.node_type in relaxations.keys()):
            ins = [values[c] for c in node.inputs.values()]
            outs = relaxations[node.node_type](ins)

            for out_conn, value in zip(node.outputs.values(), outs, strict = True):
                values[out_conn] = value

        elif (node.node_type == OUTPUT):
            (conn,) = node.inputs.values()
            outputs[node.name] = values[conn]
            
        else:
            raise ValueError(f"{node.node_type} is not a valid node type")

    return outputs

def and_Gate(inputs):
    if len(inputs) != 2:
        raise ValueError("Relaxation of AND_GATE expects exactly 2 inputs")
    
    return [inputs[0] * inputs[1]]

def not_Gate(inputs):
    if len(inputs) != 1:
        raise ValueError("Relaxation of NOT_GATE expects exactly 1 inputs")
    
    return [1 - inputs[0]]

def or_Gate(inputs):
    if len(inputs) != 2:
        raise ValueError("Relaxation of OR_GATE expects exactly 2 inputs")
    
    return [inputs[0] + inputs[1] - inputs[0] * inputs[1]]

def xor_Gate(inputs):
    if len(inputs) != 2:
        raise ValueError("Relaxation of XOR_GATE expects exactly 2 inputs")
    
    return [inputs[0] + inputs[1] - 2 * inputs[0] * inputs[1]]

relaxation_functions = {
    OR : or_Gate,
    AND : and_Gate,
    NOT : not_Gate,
    XOR : xor_Gate
}

def and_Gate_String(inputs):
    if len(inputs) != 2:
        raise ValueError("Relaxation of AND_GATE expects exactly 2 inputs")
    
    return [f"({inputs[0]} * {inputs[1]})"]

def not_Gate_String(inputs):
    if len(inputs) != 1:
        raise ValueError("Relaxation of NOT_GATE expects exactly 1 inputs")
    
    return [f"(1 - {inputs[0]})"]

def or_Gate_String(inputs):
    if len(inputs) != 2:
        raise ValueError("Relaxation of OR_GATE expects exactly 2 inputs")
    
    return [f"({inputs[0]} + {inputs[1]} - {inputs[0]} * {inputs[1]})"]

def xor_Gate_String(inputs):
    if len(inputs) != 2:
        raise ValueError("Relaxation of XOR_GATE expects exactly 2 inputs")
    
    return [f"({inputs[0]} + {inputs[1]} -  2 * {inputs[0]} * {inputs[1]})"]


relaxations_string = {
    OR : or_Gate_String,
    AND : and_Gate_String,
    NOT : not_Gate_String,
    XOR : xor_Gate_String
}
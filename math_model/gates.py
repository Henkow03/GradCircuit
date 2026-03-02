"""
This module defines the identifiers for the logic gates

These identifiers are shared between:
- The Verilog parser who is responsible for the graph generation
- The function generator who is responsible for the function generation from the graph nodes

They currently correspond to the gate type strings used by the Yosys JSON netlist format.

In current design, the parser and graph either pass them through or ignore them. Semantic meaning is assigned only during function construction
"""

import verilog_import as keys


AND = keys.AND
OR = keys.OR
NOT = keys.NOT
XOR = keys.XOR
INPUT = keys.INPUT
OUTPUT = keys.OUTPUT

ALL_GATES = {AND, OR, NOT, XOR, INPUT, OUTPUT}
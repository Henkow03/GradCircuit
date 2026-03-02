"""
Cross-validation of relaxed circuit evaluation against Verilator.

This module performs an empirical correctness check by comparing the
outputs of the relaxed circuit function with the outputs of a reference
Verilog simulation using Verilator.
"""

import numpy as np
import subprocess
import os
import shutil

from verilog_import import parse_json
from graph_representation import topological_sort
from math_model import build_forward

from .validation_util import get_circuit_path, create_dictionary, circuits
from .graph_util import get_input_names, get_output_names




def compare_outputs(circuit_name, n_samples):
    """
    Compares the outputs of the relaxed circuit function with Verilator.

    For a given benchmark circuit, random binary input vectors are generated.
    The circuit outputs are computed once using Verilator and once using
    the relaxed circuit function. The number of mismatching outputs
    is returned.

    Parameters
    ----------
    circuit_name : str
        Name of the benchmark circuit.
    n_samples : int
        Number of random binary input vectors.

    Returns
    -------
    mismatches : int
        Total number of mismatching output values across all samples.
    """

    graph = parse_json(get_circuit_path(circuit_name))
    nodes = topological_sort(graph)
    f = build_forward(nodes)

    input_names = get_input_names(graph)
    output_names = get_output_names(graph)

    inputs = create_inputs(n_samples, input_names)

    with open("validation/verilator/verilator.cpp", "w") as file:
        file.write(generate_verilator_file(circuit_name, input_names, output_names))

    run_verilator(circuit_name)

    outputs_verilator = parse_outputs()

    mismatches = 0
    for input_row, output in zip(inputs.tolist(), outputs_verilator):
        input_dict = create_dictionary(input_row, input_names)
        output_dict = f(input_dict)

        for i, name in enumerate(output_names):
            if (output_dict[name] != output[i]):
                mismatches += 1
    
    return mismatches


def generate_verilator_file(circuit_name, input_names, output_names):
    """
    Generates a C++ testbench for Verilator simulation.

    Parameters
    ----------
    circuit_name : str
        Name of the Verilog file.
    input_names : list[str]
        Names of the input signals.
    output_names : list[str]
        Names of the output signals.

    Returns
    -------
    code : str
        Generated C++ source code for Verilator.
    """
    input_assignments = "\n".join(
        f"        top->{name} = input_vec[{i}];"
        for i, name in enumerate(input_names)
    )

    output_writes = " << ".join(
        [f"(int) top->{name}" for name in output_names]
    )

    code = f"""
#include "V{circuit_name}.h"
#include "verilated.h"
#include <fstream>
#include <vector>
#include <iostream>

int main() {{
    V{circuit_name}* top = new V{circuit_name};

    std::ifstream infile("validation/verilator/inputs.txt");
    std::ofstream outfile("validation/verilator/outputs.txt");

    std::string line;
    while (std::getline(infile, line)) {{
        std::vector<int> input_vec(line.size());
        for (size_t i = 0; i < line.size(); i++)
            input_vec[i] = line[i] - '0';

{input_assignments}

        top->eval();

        outfile << {output_writes} << "\\n";
    }}

    delete top;
}}
"""
    return code


def create_inputs(n, input_names):
    """
    Generates random binary input vectors, saves them in a file and returns them.

    Parameters
    ----------
    n : int
        Number of input vectors.
    input_names : list[str]
        Names of circuit input ports.

    Returns
    -------
    data : numpy.ndarray
        Binary input matrix of shape (n, n_inputs).
    """
    num_inputs = len(input_names)

    data = np.random.randint(0, 2, size=(n, num_inputs))

    with open("validation/verilator/inputs.txt", "w") as file:
        for row in data:
            file.write("".join(map(str, row)) + "\n")
    
    return data


def run_verilator(circuit_name):
    """
    Compiles and executes the Verilog circuit using Verilator.
    """

    verilog_path = os.path.abspath(
        f"data/example_circuits/{circuit_name}.v"
    )

    cpp_path = os.path.abspath(
        "validation/verilator/verilator.cpp"
    )

    build_dir = os.path.abspath(
        "validation/verilator/obj_dir"
    )

    
    if os.path.exists(build_dir):
        shutil.rmtree(build_dir)

    subprocess.run([
        "verilator",
        "--cc",
        verilog_path,
        "--exe",
        cpp_path,
        "--Mdir",
        build_dir,
        "--build"
    ], check=True)

    executable = os.path.join(build_dir, f"V{circuit_name}")

    subprocess.run([executable], check=True)

def parse_outputs():
    """
    Parses Verilator output file.

    Returns
    -------
    outputs_verilator : list[list[int]]
        Output values produced by Verilator for each input vector.
    """
    outputs_verilator = []

    with open("validation/verilator/outputs.txt") as f:
        for line in f:
            outputs_verilator.append(
                [int(x) for x in line.strip()]
            )
    
    return outputs_verilator

if __name__ == "__main__":
    mismatches = {}
    for circuit in circuits:
        n_mismatch = compare_outputs(circuit, 10000)
        mismatches[circuit] = n_mismatch

    print(mismatches)
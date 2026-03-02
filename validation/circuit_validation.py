"""
Validation utilities for evaluating differentiable circuit representations.

This module evaluates the real-valued behavior of relaxed logical circuits
on random continuous inputs from the interval [0, 1]. It computes basic
summary statistics of the circuit outputs and exports the results in
LaTeX table format for inclusion in the evaluation chapter.
"""

import torch

from graph_representation import topological_sort
from verilog_import import parse_json
from math_model import build_forward

from .graph_util import get_input_names, get_output_names
from .validation_util import generate_continuous_batch, get_circuit_path, circuits


def get_statistics_real_values(n_samples=1000, tex_path="iscas85_table.tex"):
    """
    Evaluates multiple benchmark circuits on continuous inputs and
    exports summary statistics as a LaTeX table.

    Parameters
    ----------
    n_samples : int, optional
        Number of random input samples per circuit.
    tex_path : str, optional
        Output path for the generated LaTeX table.
    """

    results = []


    for circuit in circuits:

        circuit_path = get_circuit_path(circuit)
        stats = compute_function_statistics(circuit_path, n_samples)

        stats["circuit"] = circuit

        results.append(stats)
    
    export_latex_table(results, tex_path)
    


def evaluate_circuit_real_values(graph, n_samples=1000):
    """
    Calculates the output for a logical circuit N times on random inputs.

    Inputs are chosen from [0,1)
    
    Parameters:
    -----------
    path : String
        Location of the Yosys JSON representation of the circuit
    n_samples : int
        Number of random samples to generate
    
    Returns:
    --------
    Y : torch.tensor
        All outputs as a tensor with dimensions N x m.
        N is the number of random samples and m is the number circuit outputs

    """

    inputs_names = get_input_names(graph)

    input_dicts, _ = generate_continuous_batch(
        inputs_names,
        n_samples = n_samples,
        requires_grad = False
    )

    sorted_graph = topological_sort(graph)
    f = build_forward(sorted_graph)

    all_outputs = []

    for sample in input_dicts:
        output_dict = f(sample) 

        output_tensor = torch.stack(
            [output_dict[name] for name in get_output_names(graph)]
        )

        all_outputs.append(output_tensor)
    
    Y = torch.stack(all_outputs)

    return Y

def compute_function_statistics(path, n_samples = 1000):
    """
    Loads a circuit, evaluates it on continuous inputs, and computes
    output statistics together with structural properties.

    Parameters
    ----------
    path : str
        Path to the JSON representation of the circuit.
    n_samples : int
        Number of random input samples.

    Returns
    -------
    stats : dict
        Dictionary containing output statistics and circuit metadata.
    """
    graph = parse_json(path)

    Y = evaluate_circuit_real_values(graph, n_samples)
    stats = compute_statistics(Y)
    
    stats["N_inputs"] = len(get_input_names(graph))
    stats["N_outputs"] = len(get_output_names(graph))
    stats["N_nodes"] = len(graph.nodes)

    return stats

def compute_statistics(Y):
    stats = {
        "global_min": torch.min(Y).item(),
        "global_max": torch.max(Y).item(),
        "mean": torch.mean(Y).item(),
        "std": torch.std(Y).item()
    }

    return stats


def export_latex_table(results, tex_path):

    with open(tex_path, "w") as f:

        f.write("\\begin{tabular}{lrrrrrrr}\n")
        f.write("\\toprule\n")
        f.write("Circuit & $n_{in}$ & $n_{out}$ & Gates & Min & Max & Mean & Std \\\\\n")
        f.write("\\midrule\n")

        for r in results:
            f.write(
                f"{r['circuit']} & "
                f"{r['N_inputs']} & "
                f"{r['N_outputs']} & "
                f"{r['N_nodes']} & "
                f"{r['global_min']:.4f} & "
                f"{r['global_max']:.4f} & "
                f"{r['mean']:.4f} & "
                f"{r['std']:.4f} \\\\\n"
            )

        f.write("\\bottomrule\n")
        f.write("\\end{tabular}\n")


if __name__ == "__main__":
    get_statistics_real_values()

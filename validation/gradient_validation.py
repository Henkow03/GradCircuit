"""
Gradient-based sensitivity analysis for relaxed logical circuits.

This module evaluates the sensitivity of circuit outputs with respect to
circuit inputs by computing gradients of the relaxed circuit function.
For a given benchmark circuit, average absolute input-output gradients
are estimated over randomly sampled continuous inputs from [0, 1).

The resulting sensitivity matrix is visualized as a heatmap.

"""

import torch, time

import matplotlib.pyplot as plt
import seaborn as sns

from graph_representation import topological_sort
from verilog_import import parse_json
from math_model import build_forward

from .validation_util import generate_continuous_batch, folder_location, file_ending
from .graph_util import get_input_names, get_output_names

path = folder_location + "c7552" + file_ending

def build_hm_from_circuit():
    """
    Computes and visualizes average input-output sensitivities
    for a selected benchmark circuit.

    The sensitivities are estimated by averaging absolute gradients
    over multiple randomly sampled continuous inputs.
    """
    n_samples = 200

    
    graph = parse_json(path)

    nodes = topological_sort(graph)

    f = build_forward(nodes)

    output_names = get_output_names(graph)
    input_names = get_input_names(graph)

    start_gen = time.perf_counter()
    J_mean = compute_mean(n_samples, f, input_names, output_names)
    get_heatmap(J_mean, input_names, output_names)
    end_gen = time.perf_counter()
    print(end_gen - start_gen)


def compute_mean(n_samples, f, input_names, output_names):
    """
    Estimates the average absolute input-output gradient matrix.

    For each random input sample, gradients of each circuit output
    with respect to all circuit inputs are computed. The absolute
    gradients are accumulated and averaged across samples.

    Parameters
    ----------
    n_samples : int
        Number of random input samples.
    f : callable
        Forward function of the relaxed circuit.
    input_names : list[str]
        Names of circuit input ports.
    output_names : list[str]
        Names of circuit output ports.

    Returns
    -------
    J_mean : torch.tensor
        Matrix of shape (n_inputs, n_outputs) containing average
        absolute gradients.
    """
    inputs, X = generate_continuous_batch(input_names, n_samples, True)

    J_sum = torch.zeros(len(input_names), len(output_names))

    for k in range(n_samples):
        inp = inputs[k]
        outputs = f(inp)

        input_tensors = [inp[name] for name in input_names]

        for j, out_name in enumerate(output_names):

            retain = (j < len(output_names) - 1)

            grads = torch.autograd.grad(
                outputs[out_name],
                input_tensors,
                retain_graph=retain,
                create_graph=False,
                allow_unused=True
            )

            if not isinstance(grads, (tuple, list)):
                grads = (grads,)

            for i, g in enumerate(grads):
                if g is not None:
                    J_sum[i, j] += g.abs()

    return J_sum / n_samples


def get_heatmap(J_mean, input_names, output_names):
    """
    Visualizes the average input-output sensitivities as a heatmap.

    Parameters
    ----------
    J_mean : torch.tensor
        Average absolute gradient matrix.
    input_names : list[str]
        Circuit input port names.
    output_names : list[str]
        Circuit output port names.
    """
    plt.figure(figsize=(14, 18))

    sns.heatmap(
        J_mean,
        xticklabels=output_names,
        yticklabels=input_names,
        cmap="Reds",     
        linewidths=0.3,
        linecolor="gray"
    )

    plt.xlabel("Outputs")
    plt.ylabel("Inputs")
    plt.title("Average input–output sensitivity")
    plt.tight_layout()
    plt.savefig("heatmap.png", dpi=150, bbox_inches="tight")


if __name__ == '__main__':
    build_hm_from_circuit()


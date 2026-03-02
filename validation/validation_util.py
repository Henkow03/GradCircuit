"""
Utility functions for validation and evaluation

Here helper routines for generating input samples are provided.
Additionally convenience functions for handling benchmark circuit paths are presented.
"""

import torch

folder_location = "./data/example_circuits/"

circuits = ["c17", "c432", "c499", "c880", "c1355", "c1908", "c2670", "c3540", "c5315", "c6288", "c7552"]

file_ending = ".json"


def generate_binary_inputs(input_names, n_samples=1):
    """
    Generates random binary input samples for a given set of input ports.

    Each input port is assigned a value in {0, 1}, represented as a
    float tensor to match the expected input format of the differentiable
    circuit model.

    Parameters
    ----------
    input_names : list[str]
        Names of the circuit input ports.
    n_samples : int, optional
        Number of random input samples to generate (default: 1).

    Returns
    -------
    input_dicts : list[dict[str, torch.tensor]]
        A list of dictionaries mapping input names to binary-valued tensors.
    """
    input_dicts = []

    for _ in range(n_samples):
        sample = {}
        for name in input_names:
            sample[name] = torch.tensor(torch.randint(0, 2, (1,)).item(), dtype=torch.float32)
        input_dicts.append(sample)
    
    return input_dicts

def generate_continuous_batch(input_names, n_samples, requires_grad=False):
    """
    Generates a batch of continuous input samples in the interval [0, 1].

    This function is used to evaluate the relaxed circuit representation
    on continuous inputs.

    Parameters
    ----------
    input_names : list[str]
        Names of the circuit input ports.
    n_samples : int
        Number of input samples to generate.
    requires_grad : bool
        Whether gradients with respect to the inputs should be tracked
        (default: False).

    Returns
    -------
    input_dicts : list[dict[str, torch.tensor]]
        List of input dictionaries compatible with the circuit evaluation API.
    X : torch.Tensor
        The underlying tensor of shape (n_samples, n_inputs) used to construct
        the input dictionaries.
    """
    n_inputs = len(input_names)

    X = torch.rand(n_samples, n_inputs, requires_grad=requires_grad)

    input_dicts = []
    for i in range(n_samples):
        sample_dict = {
            name: X[i, j]
            for j, name in enumerate(input_names)
        }
        input_dicts.append(sample_dict)

    return input_dicts, X

def get_circuit_path(circuit):
    """
    Constructs the file path to a circuit description.

    Parameters
    ----------
    circuit : str
        Name of the circuit.

    Returns
    -------
    path : str
        Path to the corresponding circuit file.
    """
    return folder_location + circuit + file_ending

def create_dictionary(input_values, input_names):
    """
    Creates a name-to-value mapping for circuit inputs.

    Parameters
    ----------
    input_values : list[torch.tensor]
        Values assigned to the inputs.
    input_names : list[str]
        Names of the circuit input ports.

    Returns
    -------
    input_dict : dict[str, torch.tensor]
        Dictionary mapping input names to their corresponding values.
    """
    input_dict = {}
    for value, name in zip(input_values, input_names):
        input_dict[name] = value

    return input_dict
"""
Visualization and validation of differentiable gate relaxation functions.

This module evaluates the continuous relaxation functions used for logical
gates on the domain [0, 1] and visualizes their behavior.
"""

import numpy as np
import matplotlib.pyplot as plt

n_points = 1000 

def get_2d_plots():
    """
    Generates and saves 2D visualizations of two-input gate relaxations.

    The resulting figure shows heatmaps for the AND, OR, and XOR
    relaxation functions over the unit square.
    """
    fig, axes = plt.subplots(1, 3, figsize=(15, 4))  

    X, Y = get_binary_mesh()
    Z_and, Z_or, Z_xor = get_function_values(X, Y)

    for ax, Z, title in zip(axes, [Z_and, Z_or, Z_xor], ["AND", "OR", "XOR"]):
        c = ax.imshow(Z, extent=(0,1,0,1), origin='lower', cmap='viridis')
        ax.set_xlabel("Input A")
        ax.set_ylabel("Input B")
        ax.set_title(f"Relaxation Function {title}")
        fig.colorbar(c, ax=ax)

    plt.tight_layout()
    plt.savefig("relaxation_gates.png", dpi=300)


def get_not_plot():
    """
    Generates and saves a 1D plot of the NOT gate relaxation function.
    """
    X_not, Z_not = get_not_gate_values()

    plt.figure(figsize=(5,4))
    plt.plot(X_not, Z_not)
    plt.xlabel("Input A")
    plt.ylabel("Output")
    plt.title("Relaxation Function NOT")
    plt.grid(True)
    plt.savefig("relaxation_not.png", dpi=300)


def get_binary_mesh():
    """
    Creates a 2D mesh grid over the unit square [0, 1] × [0, 1].

    The mesh is used to evaluate two-input gate relaxation functions
    over the full continuous input domain.

    Returns
    -------
    X, Y : numpy.ndarray
        Mesh grid arrays representing the two input dimensions.
    """
    x = np.linspace(0, 1, n_points)  
    y = np.linspace(0, 1, n_points)
    X, Y = np.meshgrid(x, y)  
    return X, Y

def get_function_values(X, Y):
    Z_and = relax_and(X, Y)
    Z_or = relax_or(X, Y)
    Z_xor = relax_xor(X, Y)

    return Z_and, Z_or, Z_xor

def get_not_gate_values():
    X_not = np.linspace(0, 1, n_points)
    Z_not = relax_not(X_not)

    return X_not, Z_not


def relax_and(A, B):
    return A * B

def relax_or(A, B):
    return A + B - A * B

def relax_not(A):
    return 1 - A

def relax_xor(A, B):
    return A + B - 2 * A * B


if __name__ == "__main__":
    get_2d_plots()
    get_not_plot()

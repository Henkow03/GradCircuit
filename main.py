import torch, time

from verilog_import import parse_json
from graph_representation import topological_sort
from math_model import build_forward, build_forward_string, build_forward_steps

from validation import get_input_names


folder = "data/example_circuits/"
file_ending = ".json"

file_name = "c17"

path = folder + file_name + file_ending


def main():

    start_gen = time.perf_counter()
    f = getFunction()
    end_gen = time.perf_counter()

    print(end_gen - start_gen)


def getFunction():

    graph = parse_json(path)

    nodes = topological_sort(graph)

    f = build_forward(nodes)

    return f

def representations():
    graph = parse_json(path)

    nodes = topological_sort(graph)

    f_steps = build_forward_steps(nodes)

    input_names = get_input_names(graph)

    input = {}

    for name in input_names:
        input[name] = name
    
    execution_list = f_steps(input)

    for value, instruction in execution_list.items():
        print(f"{value} = {instruction}")

    f_string = build_forward_string(nodes)

    output_functions = f_string(input)

    print(output_functions)

    


if __name__ == '__main__':
    main()


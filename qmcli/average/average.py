import os
import numpy as np


def check_if_box_file(box_file):
    # ends with .box
    if not box_file.endswith('.box'):
        print(f'Box file \"{box_file}\" should be in box format')
        exit(1)
    # check if file exists
    if not os.path.isfile(box_file):
        print(f'Box file \"{box_file}\" does not exist')
        exit(1)

    return None


def lattice_constant_a(files):

    lattice_a = np.array([])

    # Read the energy files
    for _file in files:
        check_if_box_file(_file)
        print(f'Reading file: {_file}')
        _a = np.loadtxt(_file)[:, 1]
        lattice_a = np.append(lattice_a, _a)

    return lattice_a

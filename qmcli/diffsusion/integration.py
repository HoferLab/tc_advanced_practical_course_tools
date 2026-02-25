import numpy as np


def read_greenkubo_file(path):
    data = np.loadtxt(path, usecols=(0, 4))
    return data


def get_diffusion_integration(path):

    # Read the diffusion file
    data = read_greenkubo_file(path)

    # Integrate the data
    d = np.trapezoid(data[:, 1], data[:, 0]) / 3 * 1e-20 * 1e12

    # return the slope
    return d

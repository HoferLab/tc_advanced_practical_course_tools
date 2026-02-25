import numpy as np


def read_diffusion_file(path):
    data = np.loadtxt(path, usecols=(1, 2, 3))
    return data


def get_diffusion_linfit(path, total_time, window=5.0):

    # Read the diffusion file
    data = read_diffusion_file(path)
    # Get the length of the data
    length = len(data)
    # Get the time array in ps
    time = np.linspace(0, total_time, length)
    # Get the mean of the data x, y, z to mean
    data = np.mean(data, axis=1)

    # Fit the data to a straight line of the last half of the data time/2
    d = np.polyfit(
        time[int((total_time - window) * 500):],
        data[int((total_time - window) * 500):],
        1,
    )[0] / 2 * 1e-20 * 1e12
    # return the slope
    return d

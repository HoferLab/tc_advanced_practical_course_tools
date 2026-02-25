import argparse
import os

from ..diffsusion import get_diffusion_linfit
from PQAnalysis.utils import print_header


def check_if_diffusion_file(diffusion_file):
    # ends with .out
    if not diffusion_file.endswith('.out'):
        print(f'Diffusion file \"{diffusion_file}\" should be in out format')
        exit(1)
    # check if file exists
    if not os.path.isfile(diffusion_file):
        print(f'Diffusion file \"{diffusion_file}\" does not exist')
        exit(1)

    return None


def check_if_time(time):
    if time <= 0:
        print(f'Time \"{time}\" should be greater than 0')
        exit(1)

    return None


def check_if_window(window, time):
    if window <= 0:
        print(f'Window \"{window}\" should be greater than 0')
        exit(1)
    if window > time:
        print(f'Window \"{window}\" should be less than time \"{time}\"')
        exit(1)

    return None


def main():
    print_header()
    parser = argparse.ArgumentParser(
        description=
        'Tool to calculate the diffusion coefficient - Einstein Relation ', )
    parser.add_argument(
        '-i',
        '--input',
        default='diff.out',
        help='MSD ouput file. Default is diff.out',
    )
    parser.add_argument(
        '-t',
        '--time',
        type=float,
        default=10.0,
        help='Overall time in ps',
    )
    parser.add_argument(
        '-w',
        '--window',
        type=float,
        default=5.0,
        help='Window for the linear fit. Default is last 5 ps',
    )

    args = parser.parse_args()

    # Check if the diffusion file is in out format
    check_if_diffusion_file(args.input)
    # Check if the time is greater than 0
    check_if_time(args.time)
    # Check if the window is greater than 0 and less than time
    check_if_window(args.window, args.time)

    # Get the diffusion coefficient
    diffusion_coefficient = get_diffusion_linfit(args.input, args.time,
                                                 args.window)

    # Print the diffusion coefficient
    print(f'Diffusion coefficient: {diffusion_coefficient:.4e} m^2/s')


if __name__ == '__main__':
    main()

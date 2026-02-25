import argparse
import os

from ..diffsusion import get_diffusion_integration
from PQAnalysis.utils import print_header


def check_if_diffusion_file(green_kubo_file):
    # ends with .out
    if not green_kubo_file.endswith('.out'):
        print(f'GreenKubo file \"{green_kubo_file}\" should be in out format')
        exit(1)
    # check if file exists
    if not os.path.isfile(green_kubo_file):
        print(f'GreenKubo file \"{green_kubo_file}\" does not exist')
        exit(1)

    return None


def main():
    print_header()
    parser = argparse.ArgumentParser(
        description='Tool to calculate the diffusion coefficient - GreenKubo',
    )
    parser.add_argument(
        '-i',
        '--input',
        default='green_kubo.out',
        help='VACF ouput file. Default is green_kubo.out',
    )

    args = parser.parse_args()

    # Check if the diffusion file is in out format
    check_if_diffusion_file(args.input)

    # Get the diffusion coefficient
    diffusion_coefficient = get_diffusion_integration(args.input)

    # Print the diffusion coefficient
    print(f'Diffusion coefficient: {diffusion_coefficient:.4e} m^2/s')


if __name__ == '__main__':
    main()

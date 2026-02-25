import argparse
import os

from PQAnalysis.utils import print_header

green_kubo_input_file = \
    """target_atoms = COO;
window = {window};
gap = 1;

out_file = green_kubo.out;

time_step = 0.002;

VEL_FILES
{velocity_file}
END
"""


# Dump the input file for the green kubo calculation
def dump_input_file(window, velocity_file):
    with open('green_kubo.in', 'w') as f:
        f.write(
            green_kubo_input_file.format(window=window * 500,
                                         velocity_file=velocity_file))


# Check if the velocity file is in vel format
def check_if_velocity(velocity_file):
    # ends with .vel
    if not velocity_file.endswith('.vel'):
        print(f'Velocity file \"{velocity_file}\" should be in vel format')
        exit(1)
    # check if file exists
    if not os.path.isfile(velocity_file):
        print(f'Velocity file \"{velocity_file}\" does not exist')
        exit(1)

    return None


def main():
    print_header()

    print('Running the GreenKubo calculation - Thomas Hofer Tools\n')

    parser = argparse.ArgumentParser(
        description='Runs the VACF (not normalized!) calculation for the given input file - GreenKubo',
    )
    parser.add_argument(
        '-i',
        '--input-file',
        help='Input file for the GreenKubo calculation',
    )
    parser.add_argument(
        '-w',
        '--window',
        type=float,
        default=10.0,
        help='Window for the GreenKubo calculation (default: 10.0 ps)',
    )
    parser.add_argument(
        '-v',
        '--velocity-file',
        default='md_co2_com.vel',
        help='velocity file for the GreenKubo calculation (default: md_co2_com.vel)',
    )

    args = parser.parse_args()
    green_kubo_dir = '/media/TC_Lehre/03_PR_Fortgeschrittene_Uebungen_zu_TC_und_Comp_Chemie/zif8-h2/software/qm_tools/GreenKubo/'

    # Run the GreenKubo calculation
    # If input file is provided
    if args.input_file is not None:
        os.system(f"{green_kubo_dir}/GreenKubo {args.input_file}")

    # If velocity file is provided
    elif args.velocity_file is not None:
        check_if_velocity(args.velocity_file)
        dump_input_file(args.window, args.velocity_file)
        os.system(f"{green_kubo_dir}/GreenKubo green_kubo.in")

    # If neither input file nor velocity file is provided
    else:
        print('Input file or velocity file is required')
        exit(1)

    # Print last line of cli
    print('\n\nGreenKubo calculation finished\n')


if __name__ == '__main__':
    main()

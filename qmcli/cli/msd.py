import argparse
import os

from PQAnalysis.utils import print_header

diff_input_file = \
"""target_atoms = COO;
window = {window};
gap = 1;

out_file = diff.out;

FILES
{trajectory_file}
END
"""


# Dump the input file for the msd calculation
def dump_input_file(window, trajectory_file):
    with open('diff.in', 'w') as f:
        f.write(
            diff_input_file.format(window=window * 500,
                                   trajectory_file=trajectory_file))


# Check if the trajectory file is in xyz format
def check_if_trajectory(trajectory_file):
    # ends with .xyz
    if not trajectory_file.endswith('.xyz'):
        print(f'Trajectory file \"{trajectory_file}\" should be in xyz format')
        exit(1)
    # check if file exists
    if not os.path.isfile(trajectory_file):
        print(f'Trajectory file \"{trajectory_file}\" does not exist')
        exit(1)

    return None


def main():
    print_header()

    print('Running the MSD calculation - Thomas Hofer Tools\n')

    parser = argparse.ArgumentParser(
        description='Runs the MSD calculation for the given input file', )
    parser.add_argument(
        '-i',
        '--input-file',
        help='Input file for the MSD calculation',
    )
    parser.add_argument(
        '-w',
        '--window',
        type=float,
        default=10.0,
        help='Window for the MSD calculation (default: 10.0 ps)',
    )
    parser.add_argument(
        '-t',
        '--trajectory-file',
        default='md_co2_com.xyz',
        help='Trajectory file for the MSD calculation (default: md_co2_com.xyz)',
    )

    args = parser.parse_args()
    msd_dir = '/media/TC_Lehre/03_PR_Fortgeschrittene_Uebungen_zu_TC_und_Comp_Chemie/zif8-h2/software/qm_tools/Diffcalc/'

    # Run the MSD calculation
    # If input file is provided
    if args.input_file is not None:
        os.system(f"{msd_dir}/diffcalc {args.input_file}")

    # If trajectory file is provided
    elif args.trajectory_file is not None:
        check_if_trajectory(args.trajectory_file)
        dump_input_file(args.window, args.trajectory_file)
        os.system(f"{msd_dir}/diffcalc diff.in")

    # If neither input file nor trajectory file is provided
    else:
        print('Input file or trajectory file is required')
        exit(1)

    # Print last line of cli
    print('\n\nMSD calculation finished\n')


if __name__ == '__main__':
    main()

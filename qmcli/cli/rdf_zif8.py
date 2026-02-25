import argparse
import os

from PQAnalysis.io import TrajectoryReader
from PQAnalysis.utils import print_header

from ..postprod import get_co2_index

rdf_input_file = \
    """center_atoms = {center_str};
ligand1 = {ligand1_str};

delta_r = 0.01;

out_file = {rdf_out_file};

FILES
{trajectory_files}
END
"""


# Dump the input file for the msd calculation
def dump_input_file(
    center,
    ligand1,
    trajectory_file,
    rdf_in_file,
    rdf_out_file,
):

    if len(center) == 1:
        center_str = str(center[0])
    else:
        center_str = ", ".join(map(str, center))

    if len(ligand1) == 1:
        ligand1_str = str(ligand1[0])
    else:
        ligand1_str = ", ".join(map(str, ligand1))

    if len(trajectory_file) == 1:
        trajectory_file = trajectory_file[0]
    else:
        trajectory_file = "\n".join(trajectory_file)

    with open(rdf_in_file, 'w') as f:
        f.write(
            rdf_input_file.format(
                center_str=center_str,
                ligand1_str=ligand1_str,
                rdf_out_file=rdf_out_file,
                trajectory_files=trajectory_file,
            ))

    return None


# Check if the trajectory files are in xyz format
def check_if_trajectory(files):

    for trajectory_file in files:
        # ends with .xyz
        if not trajectory_file.endswith('.xyz'):
            print(
                f'Trajectory file \"{trajectory_file}\" should be in xyz format'
            )
            exit(1)
        # check if file exists
        if not os.path.isfile(trajectory_file):
            print(f'Trajectory file \"{trajectory_file}\" does not exist')
            exit(1)

    return None


# Check if the input string is either C or Zn
def check_input_string(input_string):
    if not (input_string == 'C' or input_string == 'Zn' or input_string == 'O'):
        print(
            f'RDF not available for \"{input_string}\" should be either C or Zn'
        )
        exit(1)

    return None


def main():
    print_header()

    print('Running the RDF calculation - Thomas Hofer Tools\n')

    parser = argparse.ArgumentParser(
        description='Runs the RDF calculation for the given trajectory', )
    parser.add_argument(
        'files',
        nargs='+',
        help='Directory containing the trajectory files',
    )
    parser.add_argument(
        '-c',
        '--center',
        type=str,
        default='C',
        help='Center atom index (default: C)',
    )
    parser.add_argument(
        '-l',
        '--ligand1',
        type=str,
        default='C',
        help='Ligand1 atom index (default: C)',
    )

    args = parser.parse_args()
    msd_dir = '/media/TC_Lehre/03_PR_Fortgeschrittene_Uebungen_zu_TC_und_Comp_Chemie/zif8-h2/software/qm_tools/RDF'

    # Check if the input string is either C or Zn
    check_input_string(args.center)
    check_input_string(args.ligand1)

    # If trajectory file is provided
    check_if_trajectory(args.files)
    traj = TrajectoryReader(args.files).frame_generator()
    topology = next(traj).topology
    empty_n_atoms = 276

    # Get the index of CO2 molecules
    co2_index = get_co2_index(topology, empty_n_atoms=empty_n_atoms)

    # Input and output file
    rdf_input_file = f'rdf_{args.center}_{args.ligand1}.in'
    rdf_out_file = f'rdf_{args.center}_{args.ligand1}.out'

    # Get the index of center atom if C
    if args.center == 'C':
        center = co2_index[:, 0].flatten()
    elif args.center == 'O':
        center = co2_index[:, 1:].flatten()
    else:
        center = [args.center]

    # Get the index of ligand1 atom if C
    if args.ligand1 == 'C':
        ligand1 = co2_index[:, 0].flatten()
    elif args.ligand1 == 'O':
        ligand1 = co2_index[:, 1:].flatten()
    else:
        ligand1 = [args.ligand1]

    dump_input_file(center, ligand1, args.files, rdf_input_file, rdf_out_file)
    os.system(f"{msd_dir}/rdf {rdf_input_file}")

    # Print last line of cli
    print('\n\RDF calculation finished\n')

    return None


if __name__ == '__main__':
    main()

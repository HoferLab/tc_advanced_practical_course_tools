import argparse

from ..postprod import extract_molecules, get_co2_index
from PQAnalysis.utils import print_header


def main():
    print_header()
    parser = argparse.ArgumentParser(
        description='Extract CO2 molecules from the trajectory as center of mass coordinates/velocities'
    )
    parser.add_argument(
        'files',
        nargs='+',
        help='Directory containing the trajectory files',
    )
    parser.add_argument(
        '-e',
        '--empty-restart-file',
        help='Restart file containing the topology of the empty system',
    )
    parser.add_argument(
        '-n',
        '--n-atoms-empty',
        type=int,
        default=276,
        help='Number of atoms in the empty system (default: 276)',
    )
    args = parser.parse_args()

    extract_molecules(
        args.files,
        args.empty_restart_file,
        args.n_atoms_empty,
        get_index_method=get_co2_index,
        output_prefix='md_co2_com.',
    )


if __name__ == '__main__':
    main()

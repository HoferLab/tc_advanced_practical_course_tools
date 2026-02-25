import argparse

from PQAnalysis.utils import print_header

from ..average import lattice_constant_a


def main():
    print_header()
    parser = argparse.ArgumentParser(
        description='Tool to average the volume from box files', )
    parser.add_argument(
        'box_files',
        nargs='+',
        help='Box files to average',
    )

    args = parser.parse_args()

    # Get the volumes
    volumes = lattice_constant_a(args.box_files)**3

    # Average the volumes
    avg_volume = volumes.mean()
    std_volume = volumes.std()
    print(f'Average volume: {avg_volume:.4f} A^3 +/- {std_volume:.4f} A^3')


if __name__ == '__main__':
    main()

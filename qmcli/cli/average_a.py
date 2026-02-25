import argparse

from PQAnalysis.utils import print_header

from ..average import lattice_constant_a


def main():
    print_header()
    parser = argparse.ArgumentParser(
        description='Tool to average the lattice constant a from box files', )
    parser.add_argument(
        'box_files',
        nargs='+',
        help='Box files to average',
    )

    args = parser.parse_args()

    # Get the lattice constant a
    lattice_a = lattice_constant_a(args.box_files)

    # Average the lattice constant a
    avg_a = lattice_a.mean()
    std_a = lattice_a.std()
    print(f'Average lattice constant a: {avg_a:.4f} A +/- {std_a:.4f} A')


if __name__ == '__main__':
    main()

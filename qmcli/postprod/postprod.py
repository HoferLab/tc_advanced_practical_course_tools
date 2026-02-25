import os
import sys

import numpy as np
from tqdm import tqdm

from PQAnalysis.io import TrajectoryReader, RestartFileReader, TrajectoryWriter
from PQAnalysis.traj import MDEngineFormat, Trajectory, TrajectoryFormat
from PQAnalysis.topology import Selection, Topology
from PQAnalysis.atomic_system import AtomicSystem
from PQAnalysis.core import Atom


# Read files ------------------------------------------------------------------
def init_traj(files):
    return TrajectoryReader(files, md_format=MDEngineFormat.PQ)


# Combine atomic systems -------------------------------------------------------
def combine_atomic_systems(
    a1,
    a2,
    attribute='pos',
):

    # Combine two atomic systems
    atoms = a1.topology.atoms + a2.topology.atoms
    # Combine positions
    conf = np.concatenate((getattr(a1, attribute), getattr(a2, attribute)),
                          axis=0)
    # Return the new atomic system
    new_atomic_sys = AtomicSystem(cell=a2.cell, topology=Topology(atoms))
    setattr(new_atomic_sys, attribute, conf)
    return new_atomic_sys


def get_empty_n_atoms(
    empty_restart_file,
    empty_n_atoms,
):

    # Check if empty_restart_file is provided and read n_atoms
    if empty_restart_file is not None:
        empty_restart_file = RestartFileReader(empty_restart_file).read()
        empty_n_atoms = empty_restart_file.topology.n_atoms
    elif empty_n_atoms == 0:
        print(
            'Empty restart file or numbers of atoms in empty system is required'
        )
        sys.exit(1)

    return empty_n_atoms


# Get H2 index ----------------------------------------------------------------
def get_h_index(
    topology,
    empty_n_atoms=0,
    empty_restart_file=None,
):

    # Check if empty_restart_file is provided and read n_atoms
    empty_n_atoms = get_empty_n_atoms(empty_restart_file, empty_n_atoms)

    # Select H atoms
    selector = Selection('H')
    # Get the index of H atoms
    h = selector.select(topology)
    # Select only H2 molecules (2 H atoms) should be at the end of the frame
    h = h[h > empty_n_atoms - 1]
    # Reshape to 2D array
    h = h.reshape((-1, 2))
    # Return the index of H2 molecules
    return h


def get_co2_index(
    topology,
    empty_n_atoms=0,
    empty_restart_file=None,
):

    # Check if empty_restart_file is provided and read n_atoms
    empty_n_atoms = get_empty_n_atoms(empty_restart_file, empty_n_atoms)

    # Select C atoms
    selector = Selection('C')
    # Get the index of C atoms
    c = selector.select(topology)
    # Select only CO2 molecules (3 atoms) should be at the end of the frame
    c = c[c > empty_n_atoms - 1]

    # fill the index of O atoms
    c = np.concatenate((c, c + 1, c + 2))

    # sort the index
    c = np.sort(c)

    # Reshape to 2D array
    c = c.reshape((-1, 3))
    # Return the index of CO2 molecules
    return c


def build_first_atomic_sys(
    frame,
    index,
    attribute='pos',
    molecule_string='HH',
    atom_masses=np.array([1.008, 1.008]),
    molecule_mass=2.016,
):
    atomic_sys = AtomicSystem()
    for j in range(len(index)):
        if attribute == 'pos':
            com = frame[index[j]].compute_com_atomic_system().pos
        else:
            # Check before using velocity
            com = np.sum(getattr(frame,
                                 attribute)[index[j]] * atom_masses[:, np.newaxis], axis=0) / molecule_mass
            com = com.reshape(-1, 3)
        com_atomic_sys = AtomicSystem(
            cell=frame.cell,
            topology=Topology(
                [Atom(molecule_string, use_guess_element=False)]),
        )
        setattr(com_atomic_sys, attribute, com)
        atomic_sys = combine_atomic_systems(
            atomic_sys,
            com_atomic_sys,
            attribute=attribute,
        )
    return atomic_sys

# Build selected trajectory ----------------------------------------------------


def build_selected_traj(
    traj,
    empty_n_atoms=0,
    empty_restart_file=None,
    attribute='pos',
    get_index_method=get_h_index,
):

    # Initialize the trajectory
    _traj = Trajectory()

    # Get the length of the trajectory
    length = np.sum(traj.calculate_number_of_frames_per_file())

    # Get the frame generator
    frames = traj.frame_generator()
    # Get the first frame
    start_frame = next(frames)

    # build index matrix
    topology = start_frame.topology
    index = get_index_method(topology, empty_n_atoms, empty_restart_file)
    atoms_masses = np.array([atom.mass for atom in topology.atoms])[index[0]]
    molecule_mass = np.sum(atoms_masses)

    # Build the first frame
    if get_index_method == get_h_index:
        atomic_sys = build_first_atomic_sys(
            start_frame, index, attribute, molecule_string='HH', atom_masses=atoms_masses, molecule_mass=molecule_mass)
    elif get_index_method == get_co2_index:
        atomic_sys = build_first_atomic_sys(
            start_frame, index, attribute, molecule_string='COO', atom_masses=atoms_masses, molecule_mass=molecule_mass)
    else:
        raise ValueError('Invalid get_index_method')

    _traj.append(atomic_sys)

    # Build trajectory
    for frame in tqdm(
            frames,
            total=length,
            desc='Building',
            unit='frame',
    ):
        new_atomic_sys = atomic_sys.copy()
        new_atomic_sys.cell = frame.cell
        if attribute == 'pos':
            cell = np.array([frame.cell.x, frame.cell.y, frame.cell.z])
            pbc = frame.pos[index] - cell * np.round(
                (frame.pos[index] - frame.pos[index[:, 0]][:, np.newaxis]) / cell)
            com = np.sum(
                pbc * atoms_masses[np.newaxis, :, np.newaxis], axis=1) / molecule_mass
        else:
            com = np.sum(
                frame.vel[index] * atoms_masses[np.newaxis, :, np.newaxis], axis=1) / molecule_mass

        setattr(new_atomic_sys, attribute, com)
        _traj.append(new_atomic_sys)

    # return trajectory and length of index
    return _traj, len(index)

# Extract molecules -----------------------------------------------------------


def extract_molecules(
    files,
    empty_restart_file=None,
    n_atoms_empty=0,
    get_index_method=get_h_index,
    output_prefix='md_h2_com.',
):

    # read trajectory
    traj_all = init_traj(files)

    # file ending
    suffix = files[0].split('.')[-1]
    output_file = output_prefix + suffix

    # select attribute
    attribute = None
    mode = None
    if suffix == 'xyz':
        attribute = 'pos'
        mode = TrajectoryFormat.XYZ
    elif suffix == 'vel':
        attribute = 'vel'
        mode = TrajectoryFormat.VEL
    else:
        print('Invalid file format')
        sys.exit(1)

    # build selected trajectory
    traj_h2, n_atoms = build_selected_traj(traj_all,
                                           n_atoms_empty,
                                           empty_restart_file,
                                           attribute=attribute,
                                           get_index_method=get_index_method
                                           )

    # write trajectory
    TrajectoryWriter(output_file, engine_format=MDEngineFormat.QMCFC,
                     mode='o').write(traj_h2, traj_type=mode)

    if suffix == 'xyz':
        # sed n_atoms error in PQAnalysis TrajectoryWriter
        os.system(f"sed -i 's/^{n_atoms}/{n_atoms + 1}/g' {output_file}")
    elif suffix == 'vel':
        # find blank line and add X
        os.system(f"sed -i 's/^$/\\nX    0.0    0.0    0.0/' {output_file}")

    return None

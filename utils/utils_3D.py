from affine_fol.affine import *
from manim import *


class PlaneE:
    def __init__(self, local_subspace_frame: AffineFrameE, axes: ThreeDAxes):
        self.subspace_frame = local_subspace_frame
        self.axes = axes

        O_point = self.subspace_frame.O_point
        basis = self.subspace_frame.basis
        vectors = basis.vectors.copy()

        while not vectors[0].basis.is_most_global_standard_basis:
            O_point = O_point.to_global_space()
            vectors = [vector.to_global_space() for vector in vectors]

        self.O_point = O_point
        self.vectors = [vector.normalize() for vector in vectors]

    def subspace_func(self, *args):
        if len(args) != len(self.vectors) or len(args) > 2:
            raise ValueError(f'Параметров всего {len(self.vectors)}')

        point = self.O_point
        for index in range(len(args)):
            point += self.vectors[index] * args[index]

        return self.axes.c2p(*point.radius_vector.coordinates)





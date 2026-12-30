from __future__ import annotations
from affine_fol.affine import *
from manim import *


class AffinePlane:
    def __init__(self, local_subspace_frame: AffineFrameE, axes: ThreeDAxes):
        self.local_standard_frame = local_subspace_frame
        self.axes = axes

        O_point = self.local_standard_frame.O_point
        basis = self.local_standard_frame.basis
        vectors = basis.vectors.copy()

        while not vectors[0].basis.is_most_global_standard_basis:
            O_point = O_point.to_global_space()
            vectors = [vector.to_global_space() for vector in vectors]

        self.O_point = O_point
        # self.vectors = [vector.normalize() for vector in vectors]
        self.vectors = [vector for vector in vectors]

    def subspace_func(self, *args):
        if len(args) != len(self.vectors) or len(args) > 2:
            raise ValueError(f'Параметров всего {len(self.vectors)}')

        point = self.O_point
        for index in range(len(args)):
            point += self.vectors[index] * args[index]

        return self.axes.c2p(*point.radius_vector.coordinates)

    def combine(self, other: AffinePlane) -> AffinePlane:
        return AffinePlane(self.local_standard_frame.combine(other.local_standard_frame), self.axes)

    def intersection(self, other: AffinePlane) -> Optional[AffinePlane | PointE]:
        result_frame = self.local_standard_frame.intersection(other.local_standard_frame)
        if result_frame is None:
            return None
        elif isinstance(result_frame, PointE):
            return result_frame
        return AffinePlane(self.local_standard_frame.intersection(other.local_standard_frame), self.axes)

    @staticmethod
    def get_pointE(cords: ndarray, global_frame: AffineFrameE) -> PointE:
        return PointE(radius_vector=VectorE(cords, global_frame.basis), frame=global_frame)


class LineE3(AffinePlane):
    def __init__(self, start_point: PointE, end_point: PointE, axes: ThreeDAxes):
        if start_point.frame != end_point.frame:
            raise ValueError("Точки заданы в разных реперах")
        if start_point.frame.basis.dimension != 3 or end_point.frame.basis.dimension != 3:
            raise ValueError("Прямые в пространстве задаются в 3-мерном базисе Евклидового пространства")

        self.start_point = start_point
        self.end_point = end_point
        self.global_standard_frame = self.start_point.frame
        self.global_standard_basis = self.global_standard_frame.basis

        # self.direction_vector = (self.end_point - self.start_point).normalize()
        self.direction_vector = (self.end_point - self.start_point)
        self.global_direction_basis = BasisE(BasisE.complete_to_entire([self.direction_vector]))
        self.global_direction_frame = AffineFrameE(self.start_point, self.global_direction_basis)

        super().__init__(AffineFrameE.standard_frame(1, (self.global_direction_frame, [0])), axes)

    def get_Line(self, **kwargs):
        return Line3D(self.start_point.radius_vector.coordinates, self.end_point.radius_vector.coordinates, **kwargs)

    @staticmethod
    def conversion(result: AffinePlane | PointE, axes: ThreeDAxes) -> Optional[PointE | LineE3 | PlaneE3]:
        if isinstance(result, PointE):
            return result

        if result.local_standard_frame.basis.dimension > 2:
            raise ValueError("С таким не работаем!")

        elif result.local_standard_frame.basis.dimension == 1:
            return LineE3(start_point=result.O_point, end_point=result.O_point + result.vectors[0], axes=axes)

        elif result.local_standard_frame.basis.dimension == 2:
            return PlaneE3(result.local_standard_frame, axes)

        return None

    def intersection(self, other: LineE3 | PlaneE3) -> Optional[PointE | LineE3 | PlaneE3]:
        return LineE3.conversion(super().intersection(other), self.axes)

    def combine(self, other: LineE3) -> Optional[PointE | LineE3 | PlaneE3]:
        return LineE3.conversion(super().combine(other), self.axes)

    def get_parametric_function(self, t_range: tuple[float, float], **kwargs) -> ParametricFunction:
        return ParametricFunction(
            lambda t: self.subspace_func(t),
            t_range=t_range, **kwargs)


class PlaneE3(AffinePlane):
    def __init__(self, local_subspace_frame: AffineFrameE, axes: ThreeDAxes):
        super().__init__(local_subspace_frame, axes)

        self.line_1 = LineE3(start_point=self.O_point, end_point=self.O_point + self.vectors[0], axes=axes)
        self.line_2 = LineE3(start_point=self.O_point, end_point=self.O_point + self.vectors[1], axes=axes)

    def intersection(self, other: LineE3 | PlaneE3) -> Optional[PointE | LineE3 | PlaneE3]:
        return LineE3.conversion(super().intersection(other), self.axes)

    def combine(self, other: LineE3) -> Optional[PointE | LineE3 | PlaneE3]:
        return LineE3.conversion(super().combine(other), self.axes)

    def get_surface(self, u_range: tuple[float, float], v_range: tuple[float, float], **kwargs) -> Surface:
        return Surface(
            lambda u, v: self.subspace_func(u, v),
            u_range=u_range, v_range=v_range, **kwargs)




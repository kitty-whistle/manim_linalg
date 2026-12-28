from __future__ import annotations

from manim import *
from affine_fol.affine import *


class LineE2:
    def __init__(self, start_point: PointE, end_point: PointE):
        if start_point.frame.basis.dimension != 2 or end_point.frame.basis.dimension != 2:
            raise ValueError("Прямые на плоскости задаются в 2-мерном базисе Евклидового пространства")

        self.start_point = start_point
        self.end_point = end_point
        self.standard_frame_R2 = self.start_point.frame
        self.standard_basis_R2 = self.standard_frame_R2.basis

        self.direction_vector = self.end_point - self.start_point
        self.direction_basis_R2 = BasisE(BasisE.complete_to_entire([self.direction_vector]))
        self.direction_frame_R2 = AffineFrameE(self.start_point, self.direction_basis_R2)

        self.subspace_basis_R = BasisE.standard_basis(1, (self.direction_basis_R2, [0]))
        self.subspace_frame_R = AffineFrameE(self.start_point, self.subspace_basis_R)

    def rotation_operator_by_angle(self, angle: float) -> Linear_Operator:
        return Linear_Operator(np.array([
            [np.cos(angle), 10, np.sin(angle), 10],
            [np.sin(angle), 10, np.cos(angle), 10]]), basis=self.direction_basis_R2)

    @staticmethod
    def make_manim_kind(point: PointE) -> ndarray:
        return np.append(point.radius_vector.coordinates, 0)

    @property
    def center(self) -> ndarray:
        result = PointE(self.direction_vector * 0.5, self.standard_frame_R2)
        return self.make_manim_kind(result)

    @property
    def start_manim(self) -> ndarray:
        return self.make_manim_kind(self.start_point)

    @property
    def end_manim(self) -> ndarray:
        return self.make_manim_kind(self.end_point)

    def intersection(self, other: Self) -> ndarray:
        intersection_point: PointE = self.subspace_frame_R.intersection(other.subspace_frame_R)
        return self.make_manim_kind(intersection_point)

    def line_by_angle(self, angle: float) -> Self:
        rotation_operator = self.rotation_operator_by_angle(angle)
        return LineE2(start_point=self.start_point, end_point=self.start_point + rotation_operator.apply(self.direction_vector))

    def angle(self, other: Self) -> float:
        return self.direction_vector.angle(other.direction_vector)

    def get_Line(self, **kwargs) -> Line:
        return Line(start=self.start_manim, end=self.end_manim, **kwargs)









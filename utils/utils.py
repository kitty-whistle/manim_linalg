from __future__ import annotations
from affine.affine import *


class LineE2:
    def __init__(self, start_point: PointE, end_point: PointE):
        if start_point.affine_frame.basis.dimension != 2 or end_point.affine_frame.basis.dimension != 2:
            raise ValueError("Прямые на плоскости задаются в 2-мерном базисе Евклидового пространства")

        self.start_point = start_point
        self.end_point = end_point

        # Ненормированный вектор, соединяющий две точки (т.е направленный отрезок прямой) ↓
        self.direction_vector = self.start_point.vec_to(self.end_point).change_basis(BasisE.standard_basis(2))

        # Базис E^2, в котором первым вектором является направляющий вектор прямой (не ОНБ) ↓
        agreed_basis_V = BasisE.complete_to_entire(self.direction_vector)

        # Нормированный вектор нормали к прямой ↓
        self.normal_vector = agreed_basis_V.vectors[1].get_orthogonal_component([0]).normalize()

        # Свободный член уравнения прямой в E^2 (Ax + By + C = 0, C := self.free_member)
        self.free_member = - self.normal_vector.coordinates[0] * self.start_point.coordinates[0] - self.normal_vector.coordinates[1] * self.start_point.coordinates[1]

    @property
    def center(self):
        return (self.start_point.coordinates + self.end_point.coordinates) / 2

    @staticmethod
    def make_manim_kind(point: PointE) -> ndarray:
        return np.append(point.coordinates, 0)

    @property
    def start_manim(self) -> ndarray:
        return self.make_manim_kind(self.start_point)

    @property
    def end_manim(self) -> ndarray:
        return self.make_manim_kind(self.end_point)


    def intersection(self, other: LineE2):
        pass









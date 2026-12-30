from __future__ import annotations

from manim import *
from affine_fol.affine import *
from utils.utils_3D import LineE3, AffinePlane


class LineE2:
    def __init__(self, start_point: PointE, end_point: PointE):
        if start_point.frame != end_point.frame:
            raise ValueError("Точки заданы в разных реперах")
        if start_point.frame.basis.dimension != 2 or end_point.frame.basis.dimension != 2:
            raise ValueError("Прямые на плоскости задаются в 2-мерном базисе Евклидового пространства")

        self.start_point = start_point
        self.end_point = end_point
        self.standard_frame_R2 = self.start_point.frame
        self.standard_basis_R2 = self.standard_frame_R2.basis

        frame_map = []
        current_frame = self.standard_frame_R2
        while not current_frame.is_most_global_frame:
            frame_map.append(current_frame)
            current_frame = current_frame.global_frame
        frame_map.reverse()
        self.frame_map = frame_map

        self.direction_vector = self.end_point - self.start_point
        self.direction_basis_R2 = BasisE(BasisE.complete_to_entire([self.direction_vector]))
        self.direction_frame_R2 = AffineFrameE(self.start_point, self.direction_basis_R2)

        self.subspace_frame_R = AffineFrameE.standard_frame(1, (self.direction_frame_R2, [0]))
        self.subspace_basis_R = self.subspace_frame_R.basis

        self.center = PointE(self.start_point.radius_vector + self.direction_vector * 0.5, self.standard_frame_R2)
        # self.to_center = LineE2(self.start_point, self.center)

    @staticmethod
    def get_pointE(cords: ndarray, global_frame: AffineFrameE) -> PointE:
        return AffinePlane.get_pointE(cords, global_frame)

    @staticmethod
    def get_manim(point: PointE) -> ndarray:
        return np.append(point.radius_vector.coordinates, 0)

    def get_Line(self, **kwargs) -> Line:
        return Line(start=self.get_manim(self.start_point), end=self.get_manim(self.end_point), **kwargs)

    def get_lineE3(self, axes: ThreeDAxes) -> LineE3:
        if self.standard_frame_R2.is_most_global_frame:
            raise ValueError("Стандартный репер (в котором заданы точки start_point, end_point) является глобальным!")

        return LineE3(self.start_point.to_most_global_frame(), self.end_point.to_most_global_frame(), axes)

    def rotation_operator_by_angle(self, angle: float) -> Linear_Operator:
        return Linear_Operator(np.array([
            [np.cos(angle), -np.sin(angle)],
            [np.sin(angle), np.cos(angle)]]), basis=self.standard_basis_R2)

    def intersection(self, other: Self) -> Optional[PointE]:
        intersection_point: PointE = self.subspace_frame_R.intersection(other.subspace_frame_R)
        return intersection_point.throw_frame_map(self.frame_map)

    def line_by_angle(self, angle: float, scale: float, start_point: Optional[PointE] = None) -> Self:
        if start_point is None:
            start_point = self.start_point

        rotation_operator = self.rotation_operator_by_angle(angle)
        new_direction_vector = rotation_operator.apply(self.direction_vector).normalize()

        return LineE2(start_point=start_point, end_point=start_point + new_direction_vector * scale)

    def angle(self, other: Self) -> float:
        return self.direction_vector.angle(other.direction_vector)

    def scale(self, scalar: float) -> Self:
        return LineE2(self.start_point + (-self.direction_vector * scalar),
                      self.start_point + self.direction_vector * scalar)

    def __neg__(self) -> Self:
        return LineE2(self.end_point, self.start_point)

    def __abs__(self) -> float:
        return abs(self.direction_vector)


class TriangleE2:
    def __init__(self, A_point: PointE, B_point: PointE, C_point: PointE):
        self.A_point = A_point
        self.B_point = B_point
        self.C_point = C_point
        self.AB_lineE2 = LineE2(A_point, B_point)
        self.BC_lineE2 = LineE2(B_point, C_point)
        self.AC_lineE2 = LineE2(A_point, C_point)

        self.opposite_sides = {self.A_point: self.BC_lineE2, self.B_point: self.AC_lineE2, self.C_point: self.AB_lineE2}
        self.adjacent_sides = {self.A_point: [self.AB_lineE2, self.AC_lineE2],
                               self.B_point: [-self.AB_lineE2, self.BC_lineE2],
                               self.C_point: [-self.AC_lineE2, -self.BC_lineE2]}

        self.perimeter = abs(self.AB_lineE2) + abs(self.BC_lineE2) + abs(self.AC_lineE2)
        self.area = 0.5 * abs(self.height(self.B_point)) * abs(self.AC_lineE2)
        self.incenter = self.bisector(self.A_point).intersection(self.bisector(self.B_point))
        self.inscribed_radius = 2 * self.area / self.perimeter
        self.centroid = self.median(self.A_point).intersection(self.median(self.B_point))
        self.orthocenter = self.height(self.A_point).intersection(self.height(self.B_point))

        self.circumscribed_center = self.AB_lineE2.line_by_angle(np.pi / 2, 1, self.AB_lineE2.center).intersection(
            self.BC_lineE2.line_by_angle(np.pi / 2, 1, self.BC_lineE2.center))
        self.circumscribed_radius = abs(LineE2(self.A_point, self.circumscribed_center))

    def height(self, vertex: PointE) -> LineE2:
        opposite_side = self.opposite_sides[vertex]
        normal_line_unnormalized = opposite_side.line_by_angle(np.pi / 2, 1, vertex)
        end_point = normal_line_unnormalized.intersection(opposite_side)
        return LineE2(vertex, end_point)

    def bisector(self, vertex: PointE) -> LineE2:
        adjacent_side_1 = self.adjacent_sides[vertex][0]
        adjacent_side_2 = self.adjacent_sides[vertex][1]
        opposite_side = self.opposite_sides[vertex]

        angle_value = adjacent_side_1.angle(adjacent_side_2) / 2

        # Откладываем угол от первой прилежащей стороны против часовой стрелки ↓
        bisector_line_unnormalized_1 = adjacent_side_1.line_by_angle(angle_value, 1)
        end_point_1 = bisector_line_unnormalized_1.intersection(opposite_side)

        # Откладываем угол от второй прилежащей стороны против часовой стрелки ↓
        bisector_line_unnormalized_2 = adjacent_side_2.line_by_angle(angle_value, 1)
        end_point_2 = bisector_line_unnormalized_2.intersection(opposite_side)

        # Два варианта биссектрисы ↓
        bis_1 = LineE2(vertex, end_point_1)
        bis_2 = LineE2(vertex, end_point_2)

        # Проверяем на корректность ↓
        if round(bis_1.angle(adjacent_side_1), 3) == round(bis_1.angle(adjacent_side_2), 3):
            return bis_1
        return bis_2

    def median(self, vertex: PointE) -> LineE2:
        opposite_side = self.opposite_sides[vertex]
        return LineE2(vertex, opposite_side.center)

    def unsigned_circle_center(self, vertex: PointE) -> PointE:
        a = abs(self.BC_lineE2)  # |BC|, напротив A
        b = abs(self.AC_lineE2)  # |AC|, напротив B
        c = abs(self.AB_lineE2)  # |AB|, напротив C

        if vertex == self.A_point:
            # I_A = (-a*A + b*B + c*C) / (-a + b + c)
            cords = (-a * self.A_point.radius_vector.coordinates
                     + b * self.B_point.radius_vector.coordinates
                     + c * self.C_point.radius_vector.coordinates) / (-a + b + c)
        elif vertex == self.B_point:
            cords = (a * self.A_point.radius_vector.coordinates
                     - b * self.B_point.radius_vector.coordinates
                     + c * self.C_point.radius_vector.coordinates) / (a - b + c)
        else:  # C
            cords = (a * self.A_point.radius_vector.coordinates
                     + b * self.B_point.radius_vector.coordinates
                     - c * self.C_point.radius_vector.coordinates) / (a + b - c)

        return PointE(VectorE(cords, self.A_point.frame.basis), self.A_point.frame)

    def unsigned_circle_radius(self, vertex: PointE) -> float:
        return self.area / (0.5 * self.perimeter - abs(self.opposite_sides[vertex].direction_vector))

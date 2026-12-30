from __future__ import annotations

from typing import Generic

from affine_fol.affine_abstract import *
from linalg_fol.linalg import *


class Point(Point_ABC, Generic[V]):
    def __init__(self, radius_vector: V, frame: AffineFrame) -> None:
        if radius_vector.basis != frame.basis:
            raise ValueError("Базисная составляющая репера и базис радиуса-вектора не совпадают!")
        self.radius_vector = radius_vector
        self.frame = frame

    def __eq__(self, other: Self) -> bool:
        return self.radius_vector == other.radius_vector

    def __add__(self, other: V) -> Self:
        return type(self)(self.radius_vector + other, self.frame)

    def __sub__(self, other: Self) -> V:
        return self.radius_vector - other.radius_vector

    def vec_to(self, other: Self) -> V:
        if self.frame != other.frame:
            raise ValueError("Точки должны быть заданы в одном репере")

        return other.radius_vector - self.radius_vector

    def change_frame(self, other_frame: AffineFrame) -> Self:
        return type(self)(self.radius_vector.change_basis(other_frame.basis), other_frame)

    def to_global_space(self) -> Self:
        return self.frame.to_global.apply(self)

    def to_local_space(self, local_frame: AffineFrame) -> Self:
        if local_frame.global_frame != self.frame:
            raise ValueError("Локальный репер не задает координаты точек подпространства пространства, в котором задана точка self")
        return local_frame.to_self.apply(self)

    def to_most_global_frame(self) -> Self:
        point = self
        while not point.frame.is_most_global_frame:
            point = point.to_global_space()

        return point

    def throw_frame_map(self, frame_map: list[AffineFrame]) -> Self:
        result = self
        for frame in frame_map:
            result = result.to_local_space(frame)
        return result

    def __hash__(self) -> int:
        return hash(tuple(np.round(self.radius_vector.coordinates, 12)))


P = TypeVar('P', bound=Point)


class AffineMapping(AffineMapping_ABC):
    def __init__(self, V_frame: AffineFrame, W_frame: AffineFrame, linear_mapping: Linear_Mapping):
        self.V_frame = V_frame
        self.W_frame = W_frame

        self.linear_mapping = linear_mapping

    def change_frame(self, new_frame_V: AffineFrame, new_frame_W: AffineFrame) -> Self:
        return type(self)(V_frame=new_frame_V, W_frame=new_frame_W, linear_mapping=self.linear_mapping.change_basis(new_frame_V.basis, new_frame_W.basis))

    def apply(self, point: Point) -> Point:
        if point.frame != self.V_frame:
            raise ValueError("Реперы точки и аффинного отображения должны совпадать!")
        return type(point)(self.linear_mapping.apply(point.radius_vector), self.W_frame)


class AffineFrame(AffineFrame_ABC):
    def __init__(self, O_point: Point, basis: Basis):
        self.is_most_global_frame = False
        self.O_point = O_point  # В репере родителя
        self.global_frame = self.O_point.frame
        self.basis = basis

        if O_point.frame.basis != basis.global_basis:
            raise ValueError("Радиус-вектор точки должен быть задан в базисе родителя")

        self.to_global = AffineMapping(V_frame=self, W_frame=self.global_frame, linear_mapping=self.basis.to_global)
        self.to_self = AffineMapping(V_frame=self.global_frame, W_frame=self, linear_mapping=self.basis.to_self)

    @classmethod
    def standard_frame(cls, dimension: int, global_data: Optional[tuple[AffineFrame, list[int]]]) -> Self:
        standard_frame = cls.__new__(cls)

        # Если global_frame - None, то и global_frame.basis.global_data - None, стандартный базис замкнется на себя (standard_basis.global_basis = standard_basis) ↓
        if global_data is None:
            standard_frame.is_most_global_frame = True
            standard_basis = Basis.standard_basis(dimension, None)
            standard_O_point = Point(radius_vector=Vector(coordinates=np.array([0 for i in range(dimension)]), basis=standard_basis), frame=standard_frame)
        else:
            standard_frame.is_most_global_frame = False
            standard_basis = Basis.standard_basis(dimension, (global_data[0].basis, global_data[1]))
            standard_O_point = global_data[0].O_point.to_local_space(global_data[0])

        standard_frame.basis = standard_basis
        standard_frame.O_point = standard_O_point

        # Если передано None вместо глобального репера, то репер self и есть глобальный ↓
        if global_data is None:
            standard_frame.global_frame = standard_frame
        else:
            standard_frame.global_frame = global_data[0]

        standard_frame.to_global = AffineMapping(V_frame=standard_frame, W_frame=standard_frame.global_frame, linear_mapping=standard_frame.basis.to_global)
        standard_frame.to_self = AffineMapping(V_frame=standard_frame.global_frame, W_frame=standard_frame, linear_mapping=standard_frame.basis.to_self)

        return standard_frame

    def __eq__(self, other: AffineFrame) -> bool:
        # ТОЛЬКО В ТАКОМ ПОРЯДКЕ, ИНАЧЕ ОН ВЫКИНЕТ РЕЙС!
        return self.basis == other.basis and self.O_point == other.O_point

    def intersection(self, other: AffineFrame) -> Optional[AffineFrame | P]:
        self_O_point = self.O_point.to_most_global_frame()
        other_O_point = other.O_point.to_most_global_frame()

        OO = self_O_point - other_O_point

        result = self.basis.intersection(other.basis, OO)
        if result is None:
            return None

        intersection_vectors, particular_solution = result
        if not intersection_vectors:
            # print(self_O_point.frame.global_frame.basis, "\n", particular_solution.basis)
            return self_O_point + particular_solution

        global_basis = type(self.basis)(type(self.basis).complete_to_entire(intersection_vectors))
        global_frame = type(self)(self_O_point.to_global_space(), global_basis)
        local_frame = type(self).standard_frame(len(intersection_vectors), (global_frame, [i for i in range(len(intersection_vectors))]))
        return local_frame

    def combine(self, other: AffineFrame) -> AffineFrame:
        self_O_point = self.O_point.to_most_global_frame()
        other_O_point = other.O_point.to_most_global_frame()

        OO = self_O_point - other_O_point
        vectors_combined = self.basis.combine(other.basis.vectors + [OO])

        global_basis = type(self.basis)(type(self.basis).complete_to_entire(vectors_combined))
        global_frame = type(self)(self_O_point.to_global_space(), global_basis)
        local_frame = type(self).standard_frame(len(vectors_combined), (global_frame, [i for i in range(len(vectors_combined))]))
        return local_frame

    # @staticmethod
    # def to_most_global_frame(point: Point) -> Point:
    #     while point.frame.is_most_global_frame:
    #         point = point.to_global_space()
    #
    #     return point


class PointE(Point[VectorE], PointE_ABC):
    radius_vector: VectorE
    frame: AffineFrameE

    def __init__(self, radius_vector: VectorE, frame: AffineFrameE):
        super().__init__(radius_vector, frame)

    def dist(self, other: Self) -> float:
        vec = self.vec_to(other)
        return abs(vec)


class AffineFrameE(AffineFrame, AffineFrameE_ABC):
    O_point: PointE
    basis: BasisE
    global_frame: AffineFrameE

    def __init__(self, O_point: PointE, basis: BasisE):
        super().__init__(O_point, basis)

    @classmethod
    def standard_frame(cls, dimension: int, global_data: Optional[tuple[AffineFrameE, list[int]]]) -> Self:
        standard_frame = cls.__new__(cls)

        # Если global_frame - None, то и global_frame.basis.global_data - None, стандартный базис замкнется на себя (standard_basis.global_basis = standard_basis) ↓
        if global_data is None:
            standard_frame.is_most_global_frame = True
            standard_basis = BasisE.standard_basis(dimension, None)
            standard_frame.basis = standard_basis
            standard_O_point = PointE(
                radius_vector=VectorE(coordinates=np.array([0 for i in range(dimension)]), basis=standard_basis),
                frame=standard_frame)
        else:
            standard_frame.is_most_global_frame = False
            standard_basis = BasisE.standard_basis(dimension, (global_data[0].basis, global_data[1]))
            standard_frame.basis = standard_basis
            standard_O_point = global_data[0].O_point.to_local_space(global_data[0]) #???

        standard_frame.O_point = standard_O_point

        # Если передано None вместо глобального репера, то репер self и есть глобальный ↓
        if global_data is None:
            standard_frame.global_frame = standard_frame
        else:
            standard_frame.global_frame = global_data[0]

        standard_frame.to_global = AffineMapping(V_frame=standard_frame, W_frame=standard_frame.global_frame, linear_mapping=standard_frame.basis.to_global)
        standard_frame.to_self = AffineMapping(V_frame=standard_frame.global_frame, W_frame=standard_frame, linear_mapping=standard_frame.basis.to_self)

        return standard_frame


if __name__ == "__main__":
    pass


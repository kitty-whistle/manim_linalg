from __future__ import annotations
from affine_abstract import *


class Point(Point_ABC):
    affine_frame: AffineFrame

    def __init__(self, coordinates: ndarray, affine_frame: AffineFrame):
        if len(coordinates) != affine_frame.basis.dimension:
            raise ValueError("Координаты вектора должны совпадать с размерностью репера")

        self.coordinates = coordinates
        self.affine_frame = affine_frame

    def __eq__(self, other: Self) -> bool:
        return np.array_equal(self.coordinates, other.coordinates) and self.affine_frame == other.affine_frame

    def __add__(self, other: Vector) -> Self:
        if self.affine_frame.basis != other.basis:
            raise ValueError("Базис векторного пространства, ассоциированного с аффинным пространством должен совпадать базисом, в котором задан вектор")

        return type(self)(coordinates=self.coordinates + other.coordinates, affine_frame=self.affine_frame)

    def __sub__(self, other: Vector) -> Self:
        return self + (-other)

    def vec_to(self, other: Self) -> Vector:
        if self.affine_frame != other.affine_frame:
            raise ValueError("Точки должны быть заданы в одном репере")

        return Vector(self.coordinates - other.coordinates, self.affine_frame.basis)


class PointE(Point, PointE_ABC):
    affine_frame: AffineFrameE

    def __init__(self, coordinates: ndarray, affine_frame: AffineFrameE):
        super().__init__(coordinates, affine_frame)

    def vec_to(self, other: Self) -> VectorE:
        if self.affine_frame != other.affine_frame:
            raise ValueError("Точки должны быть заданы в одном репере")

        return VectorE(self.coordinates - other.coordinates, self.affine_frame.basis)

    def dist(self, other: Self) -> float:
        return abs(self.vec_to(other))


class AffineFrame(AffineFrame_ABC):
    basis: Basis

    @classmethod
    def standard_affine_frame(cls, dimension: int) -> Self:
        standard_affine_frame = cls.__new__(cls)
        standard_affine_frame.O_point = np.array([0 for i in range(dimension)])
        standard_affine_frame.O_basis = Basis.standard_basis(dimension)
        return standard_affine_frame

    def __init__(self, O_point: Point, basis: Basis):
        self.O_point = O_point
        self.basis = basis

    def __eq__(self, other: AffineFrame) -> bool:
        return self.O_point == other.O_point and self.basis == other.basis


class AffineFrameE(AffineFrame, AffineFrameE_ABC):
    basis: BasisE

    def __init__(self, O_point: Point, basis: BasisE):
        super().__init__(O_point, basis)


class AffineMapping(AffineMapping_ABC):
    def __init__(self, V_frame: AffineFrame, W_frame: AffineFrame, matrix: np.ndarray):
        self.V_frame = V_frame
        self.U_frame = W_frame

        self.linear_mapping = Linear_Mapping(basis_V=V_frame.basis, basis_W=W_frame.basis, matrix=matrix)

    def change_frame(self, new_frame_V: AffineFrame, new_frame_W: AffineFrame) -> Self:
        return type(self)(V_frame=new_frame_V, W_frame=new_frame_W, matrix=self.linear_mapping.change_basis(new_frame_V.basis, new_frame_W.basis).matrix)

    def apply(self, point: Point) -> Point:
        if point.affine_frame != self.V_frame:
            raise ValueError("Реперы точки и аффинного отображения должны совпадать!")
        return self.U_frame.O_point + self.linear_mapping.apply(Vector(coordinates=point.coordinates, basis=point.affine_frame.basis))


class AffineIsomorphism(AffineIsomorphism):
    def __init__(self, V_frame: AffineFrame, U_frame: AffineFrame):
        straight_mapping_matrix = np.identity(U_frame.basis.dimension) + np.zeros((U_frame.basis.dimension, V_frame.basis.dimension - U_frame.basis.dimension))
        reverse_mapping_matrix = straight_mapping_matrix.transpose()

        self.straight_mapping = AffineMapping(V_frame, U_frame, straight_mapping_matrix)
        self.reverse_mapping = AffineMapping(U_frame, V_frame, reverse_mapping_matrix)

    def to_V(self, point_U: Point) -> Point:
        return self.reverse_mapping.apply(point_U)

    def to_U(self, point_V: Point) -> Point:
        return self.straight_mapping.apply(point_V)


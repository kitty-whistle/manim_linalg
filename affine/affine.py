from __future__ import annotations


from affine_abstract import *
from linalg.linalg import *


class Point(Point_ABC):
    def __init__(self, radius_vector: Vector, frame: AffineFrame) -> None:
        if radius_vector.basis != frame.basis:
            raise ValueError("Базисная составляющая репера и базис радиуса-вектора не совпадают!")
        self.radius_vector = radius_vector
        self.frame = frame

    def __eq__(self, other: Self) -> bool:
        return self.radius_vector == other.radius_vector

    def __add__(self, other: Vector) -> Self:
        return type(self)(self.radius_vector + other, self.frame)

    def __sub__(self, other: Vector) -> Self:
        return self + (-other)

    def vec_to(self, other: Self) -> Vector:
        if self.frame != other.affine_frame:
            raise ValueError("Точки должны быть заданы в одном репере")

        return other.radius_vector - self.radius_vector

    def change_frame(self, other_frame: AffineFrame) -> Self:
        return type(self)(self.radius_vector.change_basis(other_frame.basis), other_frame)

    def to_global_space(self) -> Self:
        return self.frame.to_global.apply(self)

    def to_local_space(self, local_frame: AffineFrame) -> Self:
        if local_frame.basis != self.frame:
            raise ValueError("Локальный репер не задает координаты точек подпространства пространсства, в котором задана точка self")
        return local_frame.to_self.apply(self)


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
        return self.W_frame.O_point + self.linear_mapping.apply(point.radius_vector)


class AffineFrame(AffineFrame_ABC):
    def __init__(self, O_point: Point, basis: Basis, global_frame: Optional[AffineFrame]):
        self.O_point = O_point
        self.basis = basis

        # Если передано None вместо глобального репера, то репер self и есть глобальный ↓
        if global_frame is None:
            self.global_frame = self
        else:
            if self.basis.global_basis != global_frame.basis:
                raise ValueError("Базис глобального линейного пространства и базисная часть глобального фрейма должны быть одинаковы")

            self.global_frame = global_frame

        self.to_global = AffineMapping(V_frame=self, W_frame=self.global_frame, linear_mapping=self.basis.to_global)
        self.to_self = AffineMapping(V_frame=self.global_frame, W_frame=self, linear_mapping=self.basis.to_self)

    @classmethod
    def standard_frame(cls, dimension: int, global_frame: Optional[AffineFrame]) -> Self:
        standard_frame = cls.__new__(cls)

        # Если global_frame - None, то и global_frame.basis.global_data - None, стандартный базис замкнется на себя (standard_basis.global_basis = standard_basis) ↓
        standard_basis = Basis.standard_basis(dimension, global_frame.basis.global_data)
        standard_frame.basis = standard_basis

        standard_O_point = Point(radius_vector=Vector(coordinates=np.array([i for i in range(dimension)]), basis=standard_basis), frame=standard_frame)
        standard_frame.O_point = standard_O_point

        # Если передано None вместо глобального репера, то репер self и есть глобальный ↓
        if global_frame is None:
            standard_frame.global_frame = standard_frame
        else:
            if global_frame.basis != standard_basis.global_basis:
                raise ValueError("Базис глобального линейного пространства и базисная часть глобального фрейма должны быть одинаковы")

            standard_frame.global_frame = global_frame

        standard_frame.to_global = AffineMapping(V_frame=standard_frame, W_frame=standard_frame.global_frame, linear_mapping=standard_frame.basis.to_global)
        standard_frame.to_self = AffineMapping(V_frame=standard_frame.global_frame, W_frame=standard_frame, linear_mapping=standard_frame.basis.to_self)

        return standard_frame

    def __eq__(self, other: AffineFrame) -> bool:
        return self.O_point == other.O_point and self.basis == other.basis and self.global_frame == other.global_frame

    def intersection(self, other: AffineFrame) -> AffineFrame | Point:
        pass





class PointE(Point, PointE_ABC):
    radius_vector: VectorE
    frame: AffineFrameE

    def __init__(self, radius_vector: VectorE, frame: AffineFrameE):
        super().__init__(radius_vector, frame)

    def dist(self, other: Self) -> float:
        vec = self.vec_to(other)

        if isinstance(vec, VectorE):
            return abs(vec)

        raise ValueError("Непредвиденная ошибка типизации! (Если все инициализированно по типам данных, этого не должно вообще произойти)")


class AffineFrameE(AffineFrame, AffineFrameE_ABC):
    O_point: PointE
    basis: BasisE
    global_frame: AffineFrameE

    def __init__(self, O_point: PointE, basis: BasisE, global_frame: Optional[AffineFrameE]):
        super().__init__(O_point, basis, global_frame)

    @classmethod
    def standard_frame(cls, dimension: int, global_frame: Optional[AffineFrameE]) -> Self:
        standard_frame = cls.__new__(cls)

        # Если global_frame - None, то и global_frame.basis.global_data - None, стандартный базис замкнется на себя (standard_basis.global_basis = standard_basis) ↓
        standard_basis = BasisE.standard_basis(dimension, global_frame.basis.global_data)
        standard_frame.basis = standard_basis

        standard_O_point = PointE(radius_vector=VectorE(coordinates=np.array([i for i in range(dimension)]), basis=standard_basis), frame=standard_frame)
        standard_frame.O_point = standard_O_point

        # Если передано None вместо глобального репера, то репер self и есть глобальный ↓
        if global_frame is None:
            standard_frame.global_frame = standard_frame
        else:
            if global_frame.basis != standard_basis.global_basis:
                raise ValueError("Базис глобального линейного пространства и базисная часть глобального фрейма должны быть одинаковы")

            standard_frame.global_frame = global_frame

        standard_frame.to_global = AffineMapping(V_frame=standard_frame, W_frame=standard_frame.global_frame, linear_mapping=standard_frame.basis.to_global)
        standard_frame.to_self = AffineMapping(V_frame=standard_frame.global_frame, W_frame=standard_frame, linear_mapping=standard_frame.basis.to_self)

        return standard_frame


from __future__ import annotations

from linalg.linalg import *


class Point_ABC(ABC):
    """
    Класс точек n-мерного аффинного пространства
    """
    @abstractmethod
    def __eq__(self, other: Self) -> bool:
        """
        Операция проверки на равенство двух точек аффинного пространства
        """
        pass

    @abstractmethod
    def __add__(self, other: Vector_ABC) -> Self:
        """
        Операция сложения точки self c вектором other
        """
        pass

    @abstractmethod
    def __sub__(self, other: Vector_ABC) -> Self:
        """
        Операция сложения точки self с вектором, противоположным вектору other
        """
        pass

    @abstractmethod
    def vec_to(self, other: Self) -> Vector_ABC:
        """
        Операция восстановления вектора, соединяющего точки self и other
        """
        pass


class PointE_ABC(Point_ABC):

    @abstractmethod
    def dist(self, other: Self) -> float:
        pass


class AffineFrame_ABC(ABC):
    """
    Класс реперов n-мерного аффинного пространства
    """

    @classmethod
    @abstractmethod
    def standard_affine_frame(cls, dimension: int) -> Self:
        pass

    @abstractmethod
    def __eq__(self, other: AffineFrame_ABC) -> bool:
        pass


class AffineFrameE_ABC(AffineFrame_ABC, ABC):
    pass


class AffineMapping_ABC(ABC):
    """
    Класс аффинных отображений f: V -> W
    """

    @abstractmethod
    def change_frame(self, new_frame_V: AffineFrame_ABC, new_frame_W: AffineFrame_ABC) -> Self:
        """
        Смена репера аффинных пространств, в которых заданы аффинные пространства
        """
        pass

    @abstractmethod
    def apply(self, point: Point_ABC) -> Point_ABC:
        """
        Применение аффинного отображения к точке
        """
        pass


class AffineIsomorphism_ABC(ABC):
    """
    Класс, отвечающий за переход от n-мерных координат подпространства U (dim U = k < n) n-мерного аффинного пространства V в аффинное пространство R^k
    """

    @abstractmethod
    def to_V(self, point_U: Point_ABC) -> Point_ABC:
        """
        Инъекция: U->V
        """
        pass

    @abstractmethod
    def to_U(self, point_V: Point_ABC) -> Point_ABC:
        """
        Инъекция: V->U
        """
        pass


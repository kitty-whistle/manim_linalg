from __future__ import annotations
from linalg_fol.linalg_abstract import *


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

    @abstractmethod
    def change_frame(self, other_frame: AffineFrame_ABC) -> Self:
        pass

    @abstractmethod
    def to_global_space(self) -> Self:
        pass

    @abstractmethod
    def to_local_space(self, local_frame: AffineFrame_ABC) -> Self:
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


class AffineFrame_ABC(ABC):
    """
    Класс реперов n-мерного аффинного пространства
    """

    @classmethod
    @abstractmethod
    def standard_frame(cls, dimension: int, global_frame: Optional[AffineFrame_ABC]) -> Self:
        pass

    @abstractmethod
    def __eq__(self, other: AffineFrame_ABC) -> bool:
        pass


class PointE_ABC(Point_ABC):

    @abstractmethod
    def dist(self, other: Self) -> float:
        pass


class AffineFrameE_ABC(AffineFrame_ABC, ABC):
    pass



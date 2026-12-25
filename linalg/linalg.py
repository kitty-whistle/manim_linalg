from __future__ import annotations
import numpy as np
from linalg_abstract import *


class Vector(Vector_ABC):

    def __init__(self, coordinates: ndarray, basis: Basis):
        """
        Конструктор класса векторов n-мерного линейного пространства V
        :param coordinates: координаты вектора в локальном базисе space.basis
        :param basis: векторное пространство, которому принадлежит вектор self
        """

        if len(coordinates) != basis.dimension:
            raise ValueError("Координаты вектора должны совпадать с количеством базисных векторов")

        self.coordinates = coordinates
        self.basis = basis

    def __eq__(self, other: Self) -> bool:
        # Равенство векторов <-> равенству координат в одном и том же базисе
        # print("\n ---------- \n", *self.basis.vectors, "\n", *other.basis.vectors, "\n ---------- \n")
        if self.basis != other.basis:
            raise ValueError("Вектора можно сравнивать только тогда, когда из базисы одинаковы!")
        return np.allclose(self.coordinates, other.coordinates) and self.basis == other.basis

    def __neg__(self) -> Self:
        return type(self)(-self.coordinates, self.basis)

    def __add__(self, other: Self) -> Self:
        if self.basis != other.basis:
            raise ValueError("Вектора можно складывать только тогда, когда их базисы одинаковы")

        return type(self)(self.coordinates + other.coordinates, self.basis)

    def __sub__(self, other: Self) -> Self:
        return self + (-other)

    def __mul__(self, other: float) -> Self:
        return type(self)(self.coordinates * other, self.basis)

    def __str__(self) -> str:
        return f"Vector(coordinates={self.coordinates}, basis={self.basis})"

    def change_basis(self, other_basis: Basis) -> Self:
        transition_matrix = self.basis.get_transition_matrix(other_basis)  # transition_matrix: self.basis -> other_basis
        new_coordinates = (np.linalg.inv(transition_matrix) @ self.coordinates.transpose()).transpose()
        return type(self)(new_coordinates, other_basis)

    def to_global_space(self) -> Self:
        return self.basis.to_global.apply(self)

    def to_local_space(self, local_basis: Basis) -> Self:
        if self.basis != local_basis.global_basis:
            raise ValueError("Локальный базис не задает локальные координаты подпространства, в котором лежит вектор")
        return local_basis.to_self.apply(self)


class Linear_Mapping(Linear_Mapping_ABC):
    def __init__(self, matrix: ndarray, basis_V: Basis, basis_W: Basis):
        """
        Конструктор класса линейных отображений φ: V -> W
        :param matrix: Матрица, в i-ом столбце которой, записаны координаты образа i-го базисного вектора basis_V в базисе basis_W.
        :param basis_V: базис пространства, из которого отображаются вектора.
        :param basis_W: базис пространства, в которое отображаются вектора
        """
        if matrix.shape[0] != basis_W.dimension or matrix.shape[1] != basis_V.dimension:
            raise ValueError("Размерность матрицы не совпадает с размерностью пространства, построенного на базисах")

        self.matrix = matrix
        self.basis_V = basis_V
        self.basis_W = basis_W

    def change_basis(self, another_basis_V: Basis, another_basis_W: Basis) -> Self:
        transition_matrix_V = self.basis_V.get_transition_matrix(another_basis_V)
        transition_matrix_W = self.basis_W.get_transition_matrix(another_basis_W)

        new_matrix = transition_matrix_W @ self.matrix @ transition_matrix_V
        return Linear_Mapping(new_matrix, another_basis_V, another_basis_W)

    def apply(self, vector: Vector) -> Vector:
        if vector.basis != self.basis_V:
            raise ValueError("Вектор задан не в том же базисе, в котором задано линейное отображение")

        coordinates = (self.matrix @ vector.coordinates.transpose()).transpose()
        return type(vector)(coordinates=coordinates, basis=self.basis_W)

    def __str__(self) -> str:
        return f"Linear_Mapping(matrix={self.matrix}, basis_V={self.basis_V}, basis_W={self.basis_W})"


class Basis(Basis_ABC):
    def __init__(self, vectors: list[Vector], global_data: Optional[tuple[Basis, list[int]]]):
        """
        Конструктор класса базисов n-мерного линейного пространства
        :param vectors: набор ЛНЗ векторов, на линейной оболочке которых строится линейное пространство.
        :param global_data: базис глобального пространства + карта
        Пояснение: Глобальное пространство - пространство, для которого пространство, построенное на линейной оболочке vectors является подпространством
        Карта: индексы векторов, являющихся образами векторов локального базиса self в глобальном базисе

        Допущение 1: размерность пространства, в котором заданы вектора, должна совпадать с количеством векторов.
        (т.е количество координат у каждого из векторов vectors должна быть равна количеству самих этих векторов)
        Это сделано для того, чтобы в рамках Vector и Basis работать только с квадратными матрицами. (Локальные координаты)
        Для перехода от базисов подпространств к базисам пространств будут служить линейные пространства.
        """

        self.vectors = vectors

        # Матрица перехода из закрепленного стандартного базиса в базис self (квадратная) ↓
        self.transition_from_standard = np.array([vector.coordinates for vector in vectors]).transpose()

        # Проверка на Допущение 1
        if self.transition_from_standard.shape[0] != self.transition_from_standard.shape[1]:
            raise ValueError("Нарушено Допущение 1 (см. __init__)")

        # Проверка на линейную независимость векторов | Существование обратной матрицы перехода ↓
        if np.linalg.det(self.transition_from_standard) == 0:
            raise ValueError("Вектора линейно зависимы")
        self.reversed_transition_from_standard = np.linalg.inv(self.transition_from_standard)

        self.dimension = len(vectors)  # Размерность линейного пространства, построенного на линейной оболочке векторов

        # Если передано None вместо глобального базиса, то базис self и есть глобальный ↓
        if global_data is None:
            self.global_basis = self
            self.map = [i for i in range(len(self.vectors))]
            self.global_data = (self.global_basis, self.map)
        else:
            self.global_basis = global_data[0]
            self.map = global_data[1]
            self.global_data = global_data

        if len(self.map) != len(self.vectors):
            raise ValueError("Карта должна ставить в соответствие каждому вектору из vecotrs какой-то вектор в базисе глобального пространства")

        # Матрица, такая что: a_ii = 1, если i есть в self.map, иначе 0 всюду ↓
        reverse_mapping_matrix = np.zeros((self.global_basis.dimension, self.dimension), dtype=int)
        for col, row in enumerate(self.map):
            reverse_mapping_matrix[row, col] = 1
        straight_mapping_matrix = reverse_mapping_matrix.transpose()
        # print("---------\n", straight_mapping_matrix, "\n\n", reverse_mapping_matrix, "\n----------\n")

        self.to_self = Linear_Mapping(matrix=straight_mapping_matrix, basis_V=self.global_basis, basis_W=self)
        self.to_global = Linear_Mapping(matrix=reverse_mapping_matrix, basis_V=self, basis_W=self.global_basis)

    @classmethod
    def standard_basis(cls, dimension: int, global_data: Optional[tuple[Basis, list[int]]]) -> Self:
        basis = cls.__new__(cls)
        basis.dimension = dimension
        basis.vectors = [Vector(coordinates=coordinates, basis=basis) for coordinates in np.identity(dimension)]
        basis.transition_from_standard = np.identity(dimension)
        basis.reversed_transition_from_standard = np.identity(dimension)

        # Если передано None вместо глобального базиса, то базис self и есть глобальный ↓
        if global_data is None:
            basis.global_basis = basis
            basis.map = [i for i in range(len(basis.vectors))]
            basis.global_data = (basis.global_basis, basis.map)
        else:
            basis.global_basis = global_data[0]
            basis.map = global_data[1]
            basis.global_data = global_data

        if len(basis.map) != len(basis.vectors):
            raise ValueError("Карта должна ставить в соответствие каждому вектору из vecotrs какой-то вектор в базисе глобального пространства")

        # Матрица, такая что: a_ii = 1, если i есть в self.map, иначе 0 всюду ↓
        reverse_mapping_matrix = np.zeros((basis.global_basis.dimension, basis.dimension), dtype=int)
        for col, row in enumerate(basis.map):
            reverse_mapping_matrix[row, col] = 1
        straight_mapping_matrix = reverse_mapping_matrix.transpose()
        # print("---------\n", straight_mapping_matrix, "\n\n", reverse_mapping_matrix, "\n----------\n")

        basis.to_self = Linear_Mapping(matrix=straight_mapping_matrix, basis_V=basis.global_basis, basis_W=basis)
        basis.to_global = Linear_Mapping(matrix=reverse_mapping_matrix, basis_V=basis, basis_W=basis.global_basis)

        return basis

    def get_transition_matrix(self, another_basis: Self) -> ndarray:
        # Это эквивалентно равенству линейных оболочек при условии Допущение 1
        if self.dimension != another_basis.dimension:
            raise ValueError("Линейные оболочки векторов базиса self и another_basis отличаются")

        return self.reversed_transition_from_standard @ another_basis.transition_from_standard

    def __eq__(self, other: Self) -> bool:
        # and self.global_basis == other.global_basis создает бесконечную рекурсию
        return self.vectors == other.vectors

    def intersection(self, other: Self) -> list[Vector]:
        # Ищем первого общего предка
        self_vectors = self.vectors.copy()
        other_vectors = other.vectors.copy()

        while self_vectors[0].basis != other_vectors[0].basis:
            self_vectors = [vector.to_global_space() for vector in self_vectors]
            other_vectors = [vector.to_global_space() for vector in other_vectors]

            if self_vectors[0].basis.global_basis == self_vectors[0].basis or other_vectors[0].basis.global_basis == other_vectors[0].basis:
                raise ValueError("У этих подпространств нет общего предка, ошибка в построении системы!")

        # Дальше ИИ наговнокодила поиск базиса ядра системы
        # ------------------------------------------------------------------------------ #
        U = np.column_stack([v.coordinates for v in self_vectors]).astype(float)
        V = np.column_stack([v.coordinates for v in other_vectors]).astype(float)

        system_matrix = np.hstack([U, -V])  # d x (m+n)

        _, s, Vt = np.linalg.svd(system_matrix, full_matrices=True)
        tol = max(system_matrix.shape) * np.finfo(float).eps * (s[0] if s.size else 1.0)
        rank = np.sum(s > tol)
        null_basis = Vt[rank:].T

        if null_basis.shape[1] == 0:
            return []

        m = len(self_vectors)
        alpha = null_basis[:m, :]
        candidates = U @ alpha

        Uc, sc, _ = np.linalg.svd(candidates, full_matrices=False)
        tol_c = max(candidates.shape) * np.finfo(float).eps * (sc[0] if sc.size else 1.0)
        r = np.sum(sc > tol_c)
        basis_matrix = Uc[:, :r]
        # ----------------------------------------------------------------------------- #

        intersection_vectors = [type(self_vectors[0])(coordinates=basis_matrix[:, i], basis=self_vectors[0].basis) for i in range(basis_matrix.shape[1])]
        return intersection_vectors


class VectorE(Vector, VectorE_ABC):
    basis: BasisE

    def __init__(self, coordinates: ndarray, basis: BasisE):
        super().__init__(coordinates, basis)

    def __matmul__(self, other: Self) -> float:
        if self.basis != other.basis:
            raise ValueError("Вектора можно умножать скалярно только тогда, когда их базисы одинаковы")

        return float(self.coordinates @ self.basis.gram_matrix @ other.coordinates.transpose())

    def __abs__(self) -> float:
        return np.sqrt(self @ self)

    def angle(self, other: Self) -> float:
        if np.isclose(abs(other), 0) or np.isclose(abs(self), 0):
            return np.pi / 2

        cos_theta = (self @ other) / (abs(self) * abs(other))
        return float(np.arccos(np.clip(cos_theta, -1.0, 1.0)))

    def normalize(self) -> Self:
        norm = abs(self)
        if np.isclose(norm, 0):
            raise ValueError("Нельзя нормировать нулевой вектор")

        return type(self)(self.coordinates / norm, self.basis)

    def get_orthogonal_projection(self, local_subspace_basis: BasisE) -> Self:
        return self - self.get_orthogonal_component(local_subspace_basis)

    def get_orthogonal_component(self, local_subspace_basis: BasisE) -> Self:
        if self.basis != local_subspace_basis.global_basis:
            raise ValueError("переданный базис не является локальным базисом подпространства пространства, в котором задан вектор self")

        # print(self.basis.gram_matrix)
        # print(local_subspace_basis.gram_matrix)
        subspace_part = [vector.to_global_space() for vector in local_subspace_basis.vectors]
        addition_part_indexes = [self.basis.vectors.index(vector) for vector in self.basis.vectors if vector.change_basis(self.basis) not in subspace_part]

        local_addition_basis = BasisE.standard_basis(dimension=len(addition_part_indexes), global_data=(self.basis, addition_part_indexes))
        self_projection_to_addition = self.to_local_space(local_addition_basis)

        orthogonal_component = VectorE(coordinates=local_addition_basis.reversed_gram_matrix @ self_projection_to_addition.coordinates.transpose(), basis=local_addition_basis)

        return orthogonal_component


class BasisE(Basis, BasisE_ABC):
    vectors: list[VectorE]

    def __init__(self, vectors: list[VectorE], global_data: Optional[tuple[BasisE, list[int]]]):
        super().__init__(vectors, global_data)

        if self.global_basis == self:
            # Если мы никуда не проецировались, то метрика представляет собой стандартное произведение C^T*C ↓
            self.gram_matrix = self.transition_from_standard.transpose() @ self.transition_from_standard
        else:
            # если мы проецировались, то уже нужно ограничение на подпространство + переход в новом базисе локального пространства ↓
            gram_matrix = self.to_self.matrix.transpose() @ self.global_basis.gram_matrix @ self.to_self.matrix
            self.gram_matrix = self.transition_from_standard.transpose() @ gram_matrix @ self.transition_from_standard

        self.reversed_gram_matrix = np.linalg.inv(self.gram_matrix)

    @classmethod
    def standard_basis(cls, dimension: int, global_data: Optional[tuple[Basis, list[int]]]) -> Self:
        basis = super().standard_basis(dimension, global_data)
        vectors = basis.vectors.copy()
        basis.vectors = [VectorE(coordinates=vector.coordinates, basis=basis) for vector in vectors]

        if basis.global_basis == basis:
            # Если мы никуда не проецировались, то метрика представляет собой стандартное произведение C^T*C ↓
            basis.gram_matrix = basis.transition_from_standard.transpose() @ basis.transition_from_standard
        else:
            # если мы проецировались, то уже нужно ограничение на подпространство ↓
            basis.gram_matrix = basis.to_self.matrix @ basis.global_basis.gram_matrix @ basis.to_self.matrix.transpose()

        basis.reversed_gram_matrix = np.linalg.inv(basis.gram_matrix)
        return basis

    def normalize(self) -> Self:
        other_vectors = self.vectors.copy()

        for vector_i_index in range(len(self.vectors)):
            vector_i = self.vectors[vector_i_index]
            new_vector_i = vector_i
            for vector_j_index in range(vector_i_index):
                vector_j = other_vectors[vector_j_index]

                # Нормировочный коэффициент ортогональности i-го вектора для j-ого участника линейной оболочки
                normalization_ij = - (new_vector_i @ vector_j) / (vector_j @ vector_j)

                new_vector_i = new_vector_i + vector_j * normalization_ij

            other_vectors[vector_i_index] = new_vector_i

        # Теперь other_basis ортогонален и имеет ту же линейную оболочку, его надо нормировать
        other_vectors = [other_vector.normalize() for other_vector in other_vectors]

        return type(self)(other_vectors, self.global_data)


class Bilinear_Function(Bilinear_Function_ABC):

    def __init__(self, matrix: ndarray, basis: Basis):
        if basis.dimension != matrix.shape[0] or matrix.shape[0] != matrix.shape[1]:
            raise ValueError("Размерность матрицы билинейной функции не совпадает с размерностью пространства, порожденного базисными векторами")

        self.matrix = matrix
        self.basis = basis

    def change_basis(self, other_basis: Basis) -> Self:
        if self.basis.dimension != other_basis.dimension:
            raise ValueError("Базисы образуют линейные оболочки разной размерности")
        new_matrix = other_basis.transition_from_standard.transpose() @ self.matrix @ other_basis.transition_from_standard
        return type(self)(new_matrix, other_basis)

    def apply(self, vector_1: Vector, vector_2: Vector) -> float:
        if vector_1.basis != self.basis or vector_2.basis != self.basis:
            raise ValueError("Вектора и билинейная функция должны быть заданы в одном и том же базисе")

        return float(vector_1.coordinates.transpose() @ self.matrix @ vector_2.coordinates)

    def __str__(self) -> str:
        return f"Bilinear_Function(matrix={self.matrix}, basis={str(self.basis)})"


class Linear_Operator(Linear_Operator_ABC):

    def __init__(self, matrix: ndarray, basis: Basis):
        if basis.dimension != matrix.shape[0] or matrix.shape[0] != matrix.shape[1]:
            raise ValueError("Размерность матрицы линейного оператора не совпадает с размерностью пространства, порожденного базисными векторами")

        self.matrix = matrix
        self.basis = basis

    def change_basis(self, other_basis: Basis) -> Self:
        if other_basis.dimension != self.basis.dimension:
            raise ValueError("Базисы образуют линейные оболочки различных размерностей")
        new_matrix = other_basis.reversed_transition_from_standard @ self.matrix @ other_basis.transition_from_standard
        return type(self)(new_matrix, other_basis)

    def apply(self, vector: Vector) -> Vector:
        if vector.basis != self.basis:
            raise ValueError("Вектор и линейные оператор заданы в разных базисах")

        coordinates = (self.matrix @ vector.coordinates.transpose()).transpose()
        return type(vector)(coordinates=coordinates, basis=self.basis)

    @property
    def eigenvectors(self) -> dict[float, Vector]:
        return {}

    def diagonalize(self) -> Self:
        pass


if __name__ == "__main__":
    global_standard_basis = BasisE.standard_basis(4, None)
    e1 = VectorE(np.array([1, 0, 0, 0]), global_standard_basis)
    e2 = VectorE(np.array([1, 1, 0, 0]), global_standard_basis)
    e3 = VectorE(np.array([0, 1, 1, 0]), global_standard_basis)
    e4 = VectorE(np.array([0, 0, 1, 1]), global_standard_basis)
    new_global_basis = BasisE([e1, e2, e3, e4], None)

    dim_2_standard_basis = BasisE.standard_basis(2, (new_global_basis, [1, 2]))
    v = VectorE(np.array([1, 2, 3, 4]), new_global_basis)
    print(v.get_orthogonal_component(dim_2_standard_basis).to_global_space())
    # Косяк на косяке короче с этой матрицей грамма
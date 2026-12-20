from affine.affine import *


class Line:
    def __init__(self, start_point: PointE, end_point: PointE):
        self.start_point = start_point
        self.end_point = end_point

        self.direction_vector = start_point.vec_to(end_point)
from utils.utils_2D import *

line_kwargs = {"stroke_color": YELLOW, "stroke_opacity": 1, "stroke_width": 4, "z_index": 0}
plane_kwargs = {"resolution": (32, 32), "checkerboard_colors": False, "fill_color": BLUE_D, "fill_opacity": 0.6, "stroke_width": 0}
dot_kwargs = {"radius": 0.01, "fill_color": PURE_MAGENTA}


class BasicPlane(ThreeDScene):
    def construct(self):
        axes = ThreeDAxes()
        standard_R3_frame = AffineFrameE.standard_frame(3, None)
        self.set_camera_orientation(phi=75 * DEGREES, theta=-45 * DEGREES, zoom=2)

        A_point = AffinePlane.get_pointE(np.array([0, 0, 0]), standard_R3_frame)
        B_point = AffinePlane.get_pointE(np.array([1, 0, 0]), standard_R3_frame)
        C_point = AffinePlane.get_pointE(np.array([0, 0, 0]), standard_R3_frame)
        D_point = AffinePlane.get_pointE(np.array([1, 0, 1]), standard_R3_frame)

        lineE3_1 = LineE3(A_point, B_point, axes)
        line_1 = lineE3_1.get_parametric_function(t_range=(-2, 2), **line_kwargs)

        lineE3_2 = LineE3(C_point, D_point, axes)
        line_2 = lineE3_2.get_parametric_function(t_range=(-2, 2), **line_kwargs)

        planeE3 = lineE3_1.combine(lineE3_2)
        plane = planeE3.get_surface(u_range=(-2, 2), v_range=(-2, 2), **plane_kwargs)

        lines = VGroup(line_1, line_2)

        self.play(Create(lines))
        self.play(TransformFromCopy(lines, plane))
        self.begin_ambient_camera_rotation(rate=2*PI/10)
        self.wait(10)
        self.stop_ambient_camera_rotation()
        self.play(FadeOut(*self.mobjects))


class LocalCoordinates(ThreeDScene):
    def construct(self):
        axes = ThreeDAxes()
        standard_R3_frame = AffineFrameE.standard_frame(3, None)
        self.set_camera_orientation(phi=75 * DEGREES, theta=-45 * DEGREES, zoom=2)

        O_pointE3 = AffinePlane.get_pointE(np.array([0, 0, 0]), standard_R3_frame)
        A_pointE3 = AffinePlane.get_pointE(np.array([1, 0, 0]), standard_R3_frame)
        B_pointE3 = AffinePlane.get_pointE(np.array([1, 0, 1]), standard_R3_frame)

        O_dot = Dot3D(**dot_kwargs).move_to(axes.c2p(O_pointE3.radius_vector.coordinates))
        A_dot = Dot3D(**dot_kwargs).move_to(axes.c2p(A_pointE3.radius_vector.coordinates))
        B_dot = Dot3D(**dot_kwargs).move_to(axes.c2p(B_pointE3.radius_vector.coordinates))

        OA_lineE3 = LineE3(O_pointE3, A_pointE3, axes)
        OA_line = OA_lineE3.get_parametric_function(t_range=(0, 1), **line_kwargs)

        OB_lineE3 = LineE3(O_pointE3, B_pointE3, axes)
        OB_line = OB_lineE3.get_parametric_function(t_range=(0, 1), **line_kwargs)

        planeE3 = OA_lineE3.combine(OB_lineE3)
        plane = planeE3.get_surface(u_range=(-1, 1), v_range=(-1, 1), **plane_kwargs)

        O_pointE2 = AffinePlane.get_pointE(np.array([0, 0]), planeE3.local_standard_frame)
        A_pointE2 = AffinePlane.get_pointE(np.array([1, 0]), planeE3.local_standard_frame)
        B_pointE2 = AffinePlane.get_pointE(np.array([0, 1]), planeE3.local_standard_frame)

        triangle_local = TriangleE2(O_pointE2, A_pointE2, B_pointE2)

        AB_lineE3 = triangle_local.BC_lineE2.get_lineE3(axes)
        AB_line = AB_lineE3.get_parametric_function(t_range=(0, 1), **line_kwargs)

        O_height_lineE3 = triangle_local.height(O_pointE2).get_lineE3(axes)
        O_height_line = O_height_lineE3.get_parametric_function(t_range=(0, 1), **line_kwargs)
        A_height_lineE3 = triangle_local.height(A_pointE2).get_lineE3(axes)
        A_height_line = A_height_lineE3.get_parametric_function(t_range=(0, 1), **line_kwargs)
        B_height_lineE3 = triangle_local.height(B_pointE2).get_lineE3(axes)
        B_height_line = B_height_lineE3.get_parametric_function(t_range=(0, 1), **line_kwargs)

        # self.play(DrawBorderThenFill(A_dot), DrawBorderThenFill(B_dot), DrawBorderThenFill(C_dot), DrawBorderThenFill(D_dot))
        # self.play(Create(lines))
        # self.play(TransformFromCopy(lines, plane))
        # self.begin_ambient_camera_rotation(rate=2*PI/10)
        # self.wait(10)
        # self.stop_ambient_camera_rotation()


if __name__ == "__main__":
    axes = ThreeDAxes()
    standard_R3_frame = AffineFrameE.standard_frame(3, None)

    O_pointE3 = AffinePlane.get_pointE(np.array([0, 0, 0]), standard_R3_frame)
    A_pointE3 = AffinePlane.get_pointE(np.array([1, 0, 0]), standard_R3_frame)
    B_pointE3 = AffinePlane.get_pointE(np.array([1, 0, 1]), standard_R3_frame)

    O_dot = Dot3D(**dot_kwargs).move_to(axes.c2p(O_pointE3.radius_vector.coordinates))
    A_dot = Dot3D(**dot_kwargs).move_to(axes.c2p(A_pointE3.radius_vector.coordinates))
    B_dot = Dot3D(**dot_kwargs).move_to(axes.c2p(B_pointE3.radius_vector.coordinates))

    OA_lineE3 = LineE3(O_pointE3, A_pointE3, axes)
    OA_line = OA_lineE3.get_parametric_function(t_range=(0, 1), **line_kwargs)

    OB_lineE3 = LineE3(O_pointE3, B_pointE3, axes)
    OB_line = OB_lineE3.get_parametric_function(t_range=(0, 1), **line_kwargs)

    planeE3 = OA_lineE3.combine(OB_lineE3)
    plane = planeE3.get_surface(u_range=(-1, 1), v_range=(-1, 1), **plane_kwargs)

    O_pointE2 = AffinePlane.get_pointE(np.array([0, 0]), planeE3.local_standard_frame)
    A_pointE2 = AffinePlane.get_pointE(np.array([1, 0]), planeE3.local_standard_frame)
    B_pointE2 = AffinePlane.get_pointE(np.array([0, 1]), planeE3.local_standard_frame)

    triangle_local = TriangleE2(O_pointE2, A_pointE2, B_pointE2)

    AB_lineE3 = triangle_local.BC_lineE2.get_lineE3(axes)
    AB_line = AB_lineE3.get_parametric_function(t_range=(0, 1), **line_kwargs)

    lines = VGroup(OA_line, OB_line, AB_line)

    O_height_lineE3 = triangle_local.height(O_pointE2).get_lineE3(axes)
    O_height_line = O_height_lineE3.get_parametric_function(t_range=(0, 1), **line_kwargs)
    A_height_lineE3 = triangle_local.height(A_pointE2).get_lineE3(axes)
    A_height_line = A_height_lineE3.get_parametric_function(t_range=(0, 1), **line_kwargs)
    B_height_lineE3 = triangle_local.height(B_pointE2).get_lineE3(axes)
    B_height_line = B_height_lineE3.get_parametric_function(t_range=(0, 1), **line_kwargs)

    # Есть траблы какие-то с отложением высот (пересечения работают)

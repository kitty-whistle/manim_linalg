# Manim Linalg (difgem)
Аддон manim для упрощения построений 

### Некоторые примеры: 
![BasicPlane.gif](gifs/BasicPlane.gif)
```python
from utils.utils_3D import *
line_kwargs = {"stroke_color": YELLOW, "stroke_opacity": 1, "stroke_width": 4, "z_index": 0}
plane_kwargs = {"resolution": (32, 32), "checkerboard_colors": False, "fill_color": BLUE_D, "fill_opacity": 0.6, "stroke_width": 0}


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
```

![LocalCoordinates.gif](gifs/LocalCoordinates.gif)
```python
from utils.utils_2D import *

dot_kwargs = {"radius": 0.01, "fill_color": PURE_MAGENTA, "z_index": 0}
plane_kwargs = {"resolution": (32, 32), "checkerboard_colors": False, "fill_color": BLUE_D, "fill_opacity": 0.6, "stroke_width": 0}
dash_kwargs = {"stroke_opacity": 1, "stroke_width": 2.5, "z_index": 1}
line_kwargs = {"stroke_color": YELLOW, "stroke_opacity": 1, "stroke_width": 3, "z_index": 0}


class LocalCoordinates(ThreeDScene):
    def construct(self):
        axes = ThreeDAxes()
        standard_R3_frame = AffineFrameE.standard_frame(3, None)

        O_pointE3 = AffinePlane.get_pointE(np.array([0, 0, 0]), standard_R3_frame)
        A_pointE3 = AffinePlane.get_pointE(np.array([1, 0, 0]), standard_R3_frame)
        B_pointE3 = AffinePlane.get_pointE(np.array([0, 1, 0]), standard_R3_frame)

        O_dot = Dot3D(**dot_kwargs).move_to(axes.c2p(O_pointE3.radius_vector.coordinates))
        A_dot = Dot3D(**dot_kwargs).move_to(axes.c2p(A_pointE3.radius_vector.coordinates))
        B_dot = Dot3D(**dot_kwargs).move_to(axes.c2p(B_pointE3.radius_vector.coordinates))

        OA_lineE3 = LineE3(O_pointE3, A_pointE3, axes)
        OB_lineE3 = LineE3(O_pointE3, B_pointE3, axes)

        planeE3 = OA_lineE3.combine(OB_lineE3)
        plane = planeE3.get_surface(u_range=(-1, 1), v_range=(-1, 1), **plane_kwargs)

        O_pointE2 = AffinePlane.get_pointE(np.array([0, 0]), planeE3.local_standard_frame)
        A_pointE2 = AffinePlane.get_pointE(np.array([1, 0]), planeE3.local_standard_frame)
        B_pointE2 = AffinePlane.get_pointE(np.array([0, 1]), planeE3.local_standard_frame)

        triangleE2 = TriangleE2(O_pointE2, A_pointE2, B_pointE2)
        OA_line = triangleE2.AB_lineE2.get_lineE3(axes).get_parametric_function(t_range=(0, 1), **line_kwargs)
        OB_line = triangleE2.AC_lineE2.get_lineE3(axes).get_parametric_function(t_range=(0, 1), **line_kwargs)
        AB_line = triangleE2.BC_lineE2.get_lineE3(axes).get_parametric_function(t_range=(0, 1), **line_kwargs)

        median_A = triangleE2.median(O_pointE2)
        median_B = triangleE2.median(A_pointE2)
        median_C = triangleE2.median(B_pointE2)

        BM1 = LineE2(B_pointE2, median_A.end_point)
        dash_BM1 = BM1.line_by_angle(angle=PI / 2, start_point=BM1.center, scale=0.05).get_lineE3(
            axes).get_parametric_function(
            t_range=(0, 1), stroke_color=GREEN, **dash_kwargs
        ).move_to(axes.c2p(BM1.center.to_most_global_frame().radius_vector.coordinates))

        M1C = LineE2(median_A.end_point, A_pointE2)
        dash_M1C = M1C.line_by_angle(angle=PI / 2, start_point=M1C.center, scale=0.05).get_lineE3(
            axes).get_parametric_function(
            t_range=(0, 1), stroke_color=GREEN, **dash_kwargs
        ).move_to(axes.c2p(M1C.center.to_most_global_frame().radius_vector.coordinates))

        CM2 = LineE2(B_pointE2, median_B.end_point)
        dash_CM2 = CM2.line_by_angle(angle=PI / 2, start_point=CM2.center, scale=0.05).get_lineE3(
            axes).get_parametric_function(
            t_range=(0, 1), stroke_color=RED, **dash_kwargs
        ).move_to(axes.c2p(CM2.center.to_most_global_frame().radius_vector.coordinates))

        M2A = LineE2(median_B.end_point, O_pointE2)
        dash_M2A = M2A.line_by_angle(angle=PI / 2, start_point=M2A.center, scale=0.05).get_lineE3(
            axes).get_parametric_function(
            t_range=(0, 1), stroke_color=RED, **dash_kwargs
        ).move_to(axes.c2p(M2A.center.to_most_global_frame().radius_vector.coordinates))

        AM3 = LineE2(A_pointE2, median_C.end_point)
        dash_AM3 = AM3.line_by_angle(angle=PI / 2, start_point=AM3.center, scale=0.05).get_lineE3(
            axes).get_parametric_function(
            t_range=(0, 1), stroke_color=PURE_MAGENTA, **dash_kwargs
        ).move_to(axes.c2p(AM3.center.to_most_global_frame().radius_vector.coordinates))

        M3B = LineE2(median_C.end_point, O_pointE2)
        dash_M3B = M3B.line_by_angle(angle=PI / 2, start_point=M3B.center, scale=0.05).get_lineE3(
            axes).get_parametric_function(
            t_range=(0, 1), stroke_color=PURE_MAGENTA, **dash_kwargs
        ).move_to(axes.c2p(M3B.center.to_most_global_frame().radius_vector.coordinates))

        median_A = triangleE2.median(O_pointE2).get_lineE3(axes).get_parametric_function(t_range=(0, 1), **line_kwargs)
        median_B = triangleE2.median(A_pointE2).get_lineE3(axes).get_parametric_function(t_range=(0, 1), **line_kwargs)
        median_C = triangleE2.median(B_pointE2).get_lineE3(axes).get_parametric_function(t_range=(0, 1), **line_kwargs)
        M1 = Dot3D(**dot_kwargs).move_to(axes.c2p(triangleE2.median(O_pointE2).end_point.to_most_global_frame().radius_vector.coordinates))
        M2 = Dot3D(**dot_kwargs).move_to(axes.c2p(triangleE2.median(A_pointE2).end_point.to_most_global_frame().radius_vector.coordinates))
        M3 = Dot3D(**dot_kwargs).move_to(axes.c2p(triangleE2.median(B_pointE2).end_point.to_most_global_frame().radius_vector.coordinates))
        Interception_pointE3 = triangleE2.centroid.to_most_global_frame()
        Interception = Dot3D(**dot_kwargs).move_to(axes.c2p(Interception_pointE3.radius_vector.coordinates))

        dashed_median_A = DashedVMobject(median_A, num_dashes=20, dashed_ratio=0.5, equal_lengths=True)
        dashed_median_B = DashedVMobject(median_B, num_dashes=20, dashed_ratio=0.5, equal_lengths=True)
        dashed_median_C = DashedVMobject(median_C, num_dashes=20, dashed_ratio=0.5, equal_lengths=True)

        D_cords = triangleE2.centroid.to_most_global_frame().radius_vector.coordinates + [0, 0, 1]
        D_pointE3 = PointE(VectorE(D_cords, standard_R3_frame.basis), standard_R3_frame)
        D_dot = Dot3D(**dot_kwargs).move_to(axes.c2p(D_pointE3.radius_vector.coordinates))

        OD = LineE3(O_pointE3, D_pointE3, axes).get_parametric_function(t_range=(0, 1), **line_kwargs)
        AD = LineE3(A_pointE3, D_pointE3, axes).get_parametric_function(t_range=(0, 1), **line_kwargs)
        BD = LineE3(B_pointE3, D_pointE3, axes).get_parametric_function(t_range=(0, 1), **line_kwargs)

        DI = LineE3(D_pointE3, Interception_pointE3, axes).get_parametric_function(t_range=(0, 1), **line_kwargs)
        dashed_DI = DashedVMobject(DI, num_dashes=20, dashed_ratio=0.5, equal_lengths=True)

        self.play(DrawBorderThenFill(O_dot), DrawBorderThenFill(A_dot), DrawBorderThenFill(B_dot))
        self.wait()
        lines_group = VGroup(OA_line, OB_line, AB_line)
        self.play(Create(lines_group))
        self.wait()
        self.play(TransformFromCopy(lines_group, plane))
        self.wait()
        self.move_camera(phi=60 * DEGREES, theta=-45 * DEGREES, zoom=4, run_time=2)
        self.wait()
        self.play(DrawBorderThenFill(M1), DrawBorderThenFill(M2), DrawBorderThenFill(M3), DrawBorderThenFill(Interception))
        self.wait()
        self.play(Create(dash_BM1), Create(dash_M1C), Create(dash_CM2), Create(dash_M2A), Create(dash_AM3), Create(dash_M3B))
        self.wait()
        self.play(Create(dashed_median_A), Create(dashed_median_B), Create(dashed_median_C))
        self.wait()
        self.play(DrawBorderThenFill(D_dot))
        self.wait()
        self.play(Create(OD), Create(AD), Create(BD), Create(dashed_DI))
        self.wait()
        self.begin_ambient_camera_rotation(rate=2 * PI / 10)
        self.wait(10)
        self.stop_ambient_camera_rotation()
        self.wait()
        self.play(FadeOut(*self.mobjects))
```
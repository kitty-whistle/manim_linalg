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
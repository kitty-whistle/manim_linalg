from manim import *
import numpy as np

class TangentPlaneMoving(ThreeDScene):
    def construct(self):
        axes = ThreeDAxes()
        sphere = Sphere(radius=1, color=BLUE, resolution=(20, 20))

        # Параметр движения: угол theta от северного полюса (0) вниз по меридиану
        theta = ValueTracker(0.0)

        # Точка на сфере: (sin(theta), 0, cos(theta))
        def A_math():
            t = theta.get_value()
            return np.array([np.sin(t), 0.0, np.cos(t)])

        # Точка (пересоздаётся при движении)
        A_dot = always_redraw(lambda: Dot3D(
            point=axes.c2p(*A_math()),
            color=RED,
            radius=0.08
        ))

        # Касательная плоскость в точке A:
        # x0*(x - x0) + y0*(y - y0) + z0*(z - z0) = 0
        # => z = z0 - (x0*(x - x0) + y0*(y - y0)) / z0
        def plane_func(u, v):
            A = A_math()
            x0, y0, z0 = A
            if abs(z0) < 1e-3:
                # Вблизи экватора плоскость почти вертикальная — избегаем деления на ~0
                z0 = np.sign(z0) * 1e-3 if z0 != 0 else 1e-3
            z = z0 - (x0 * (u - x0) + y0 * (v - y0)) / z0
            return axes.c2p(u, v, z)

        plane = always_redraw(lambda: Surface(
            plane_func,
            u_range=[-1.5, 1.5],
            v_range=[-1.5, 1.5],
            resolution=(12, 12),
            fill_opacity=0.45,
            checkerboard_colors=[BLUE, BLUE_E],
        ))

        self.set_camera_orientation(phi=75 * DEGREES, theta=-45 * DEGREES)
        self.add(axes, sphere, plane, A_dot)

        # Анимация: theta от 0 до 60° (точка едет от полюса вниз по меридиану)
        self.play(theta.animate.set_value(360 * DEGREES), run_time=10, rate_func=smooth)
        self.wait(1)

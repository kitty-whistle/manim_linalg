from utils.utils_3D import *
subspace_kwargs = {}


class Scene(ThreeDScene):
    def construct(self):
        axes = ThreeDAxes()

        standard_frame_R3 = AffineFrameE.standard_frame(3, None)
        standard_basis_R3 = standard_frame_R3.basis
        O_point = PointE(VectorE(np.array([0, 0, 0]), standard_basis_R3), standard_frame_R3)

        v1 = VectorE(np.array([1, 2, 3]), standard_basis_R3)
        v2 = VectorE(np.array([4, 5, 6]), standard_basis_R3)
        custom_basis_R3 = BasisE(BasisE.complete_to_entire([v1, v2]))

        local_subspace_basis_R2 = BasisE.standard_basis(2, (custom_basis_R3, [0, 1]))
        local_subspace_frame_R2 = AffineFrameE(O_point, local_subspace_basis_R2)

        planeE = PlaneE(local_subspace_frame_R2, axes)
        surface = Surface(
            lambda u, v: planeE.subspace_func(u, v),
            u_range=(-2, 2), v_range=(-2, 2), **subspace_kwargs
        )

        self.add(surface)
        self.add(axes)
        self.set_camera_orientation(phi=75 * DEGREES, theta=-45 * DEGREES)
        self.begin_ambient_camera_rotation(rate=2*PI/10)   # rate — радиан/сек
        self.wait(10)
        self.stop_ambient_camera_rotation()


if __name__ == "__main__":
    pass
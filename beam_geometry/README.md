# Beam geometry

[Geometry](geometry.py) · [Scene importer](scene.py) · [Tests](test_geometry.py)

For source S and focus I, the inward direction is u = (I − S)/‖I − S‖. A point on the ray is S + t u. Divide S minus the head centre and u componentwise by the semiaxes to obtain v and w. The surface equation is (w·w)t² + 2(v·w)t + v·v − 1 = 0. The smaller positive root gives the entry point E and the larger gives the exit. A tangent has zero in-head length.

For any P, depth is d = (P − E)·u. Radial distance is ‖P − E − d u‖. The sign of d distinguishes upstream points from points downstream of the skin. In the assignment model the head is centred at the origin with semiaxes (80, 100, 80), and the common focus is (−30, 60, 0).

**Hand checks.** For a superior beam aimed at the origin, the entry is (0, 0, 80). Point (3, 4, 20) has radial distance 5 and depth 60. For an oblique source at (200, 0, 200) and target at the origin, the entry is (80/√2, 0, 80/√2). The scene loader takes the endpoint farthest from the focus as the source, consistent with the prototype's source-to-focus segments.

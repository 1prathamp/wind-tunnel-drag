"""Writes the drawing of one shape in the wind tunnel, for the mesh program gmsh.

How to use it:  python3 make_mesh.py cylinder 1.714 1 shape.geo
                (shape, distance from the middle to the wall, mesh size, file to write)

Every shape is 1 long or 1 wide, and the air comes from the left.
Mesh size 1 is normal, and 0.7 makes every cell 0.7 times as big.
"""
import math
import sys


def cylinder():
    """A circle that is 1 wide. Each point is x, y and how big the cells are there."""
    points = []
    for i in range(240):
        angle = 2 * math.pi * i / 240
        points.append((0.5 * math.cos(angle), 0.5 * math.sin(angle), 0.015))
    return points, []


def box(length, height, corner):
    """A rectangle, for the two flat plates. Small cells at the corners, bigger in between."""
    x = length / 2
    y = height / 2
    points = [(-x, -y, corner), (0, -y, 5 * corner), (x, -y, corner), (x, 0, corner),
              (x, y, corner), (0, y, 5 * corner), (-x, y, corner), (-x, 0, corner)]
    return points, [0, 2, 4, 6]  # the second list says which points are sharp corners


def plate_across():
    """The plate standing up. Same shape, but its long side faces the wind."""
    x = 0.213 / 3.51 / 2
    corner = 0.008
    points = [(-x, -0.5, corner), (x, -0.5, corner), (x, 0, 4 * corner), (x, 0.5, corner),
              (-x, 0.5, corner), (-x, 0, 4 * corner)]
    return points, [0, 1, 3, 4]


def airfoil(backwards):
    """A NACA 0012. We don't know which airfoil the lab has, so this one is a guess."""
    n = 150
    top = []
    for i in range(n + 1):
        # this bunches the points up at the nose and the tail, where it curves the most
        x = 0.5 * (1 - math.cos(math.pi * i / n))
        # the formula for this family of airfoils. -0.1036 closes the tail to a point
        y = 0.6 * (0.2969 * math.sqrt(x) - 0.1260 * x - 0.3516 * x ** 2
                   + 0.2843 * x ** 3 - 0.1036 * x ** 4)
        size = 0.003 + 0.03 * x * (1 - x)
        top.append((x, y, size))

    # go along the bottom from the nose to the tail, then back along the top
    points = []
    for x, y, size in top:
        points.append((x, -y, size))
    for x, y, size in reversed(top[1:-1]):
        points.append((x, y, size))
    tail = n

    if backwards:  # turn it around, so the tail points at the wind
        turned = []
        for x, y, size in points:
            turned.append((1 - x, -y, size))
        points = turned
    return points, [tail]


def get_shape(name):
    if name == "cylinder":
        return cylinder()
    if name == "plate-along":
        return box(1, 0.213 / 3.5, 0.004)
    if name == "plate-across":
        return plate_across()
    if name == "airfoil":
        return airfoil(False)
    if name == "airfoil-reversed":
        return airfoil(True)
    raise SystemExit("I don't know the shape " + name)


def main():
    name = sys.argv[1]
    half = float(sys.argv[2])
    scale = float(sys.argv[3])
    points, corners = get_shape(name)

    text = "// made by make_mesh.py\n"

    # the shape
    count = len(points)
    for i in range(count):
        x, y, size = points[i]
        text += f"Point({i + 1}) = {{{x:.8f}, {y:.8f}, 0, {size * scale:.6f}}};\n"
    for i in range(count):
        text += f"Line({i + 1}) = {{{i + 1}, {(i + 1) % count + 1}}};\n"
    text += f"Curve Loop(1) = {{1:{count}}};\n"

    # the tunnel: 10 in front, 20 behind, and the walls above and below
    far = max(0.1, half / 12) * scale
    text += f"Point(901) = {{-10, {-half}, 0, {far}}};\n"
    text += f"Point(902) = {{20, {-half}, 0, {far}}};\n"
    text += f"Point(903) = {{20, {half}, 0, {far}}};\n"
    text += f"Point(904) = {{-10, {half}, 0, {far}}};\n"
    text += "Line(901) = {901, 902};\nLine(902) = {902, 903};\n"
    text += "Line(903) = {903, 904};\nLine(904) = {904, 901};\n"
    text += "Curve Loop(2) = {901:904};\nPlane Surface(1) = {2, 1};\n"

    # small cells around the shape and in its wake
    text += "Field[1] = Box;\n"
    text += f"Field[1].VIn = {0.035 * scale}; Field[1].VOut = {far};\n"
    text += "Field[1].XMin = -0.8; Field[1].XMax = 4; Field[1].YMin = -1; Field[1].YMax = 1;\n"
    text += "Field[1].Thickness = 3;\n"
    text += "Field[2] = Box;\n"
    text += f"Field[2].VIn = {0.08 * scale}; Field[2].VOut = {far};\n"
    text += "Field[2].XMin = 0; Field[2].XMax = 12; Field[2].YMin = -1.6; Field[2].YMax = 1.6;\n"
    text += "Field[2].Thickness = 5;\n"
    text += "Field[3] = Min;\nField[3].FieldsList = {1, 2};\nBackground Field = 3;\n"

    # very thin layers of cells on the surface, each 1.15 times as thick as the one before
    text += "Field[4] = BoundaryLayer;\n"
    text += f"Field[4].CurvesList = {{1:{count}}};\n"
    # the plate that faces the wind is all pressure and no friction, so its first cell can be thicker.
    # Thin cells packed around its corners made the time steps so small that it would have taken days
    first = 0.0002
    if name == "plate-across":
        first = 0.004
        corners = []
    text += f"Field[4].Size = {first * scale};\nField[4].Ratio = 1.15;\n"
    text += "Field[4].Thickness = 0.03;\nField[4].Quads = 1;\n"
    if corners:
        numbers = []
        for corner in corners:
            numbers.append(str(corner + 1))
        text += "Field[4].FanPointsList = {" + ", ".join(numbers) + "};\n"
    text += "BoundaryLayer Field = 4;\n"

    # turn the triangles into four-sided cells, and make it one cell thick
    text += "Mesh.Algorithm = 6;\nMesh.RecombinationAlgorithm = 1;\nRecombine Surface {1};\n"
    text += "out[] = Extrude {0, 0, 1} { Surface{1}; Layers{1}; Recombine; };\n"
    text += 'Physical Surface("frontAndBack") = {1, out[0]};\n'
    text += 'Physical Volume("air") = {out[1]};\n'
    text += 'Physical Surface("sides") = {out[2], out[4]};\n'
    text += 'Physical Surface("outlet") = {out[3]};\n'
    text += 'Physical Surface("inlet") = {out[5]};\n'
    text += f'Physical Surface("body") = {{out[{{6:{5 + count}}}]}};\n'

    with open(sys.argv[4], "w") as file:
        file.write(text)


if __name__ == "__main__":
    main()

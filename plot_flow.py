"""Draws the air speed around four of the shapes, saved as images/flow.png."""
import matplotlib
matplotlib.use("Agg")  # no window, just save the file
import matplotlib.pyplot as plt

from make_mesh import get_shape

DARK = "#15171f"
GREY = "#555b6e"

# make the plot look a bit nicer
plt.rcParams.update({
    "font.size": 11, "text.color": DARK, "axes.labelcolor": DARK, "axes.edgecolor": GREY,
    "xtick.color": GREY, "ytick.color": GREY, "axes.spines.top": False, "axes.spines.right": False,
})

# the runs to draw, and a title. All four in our tunnel at 30 Hz
SHAPES = [
    ("plate-across", "Plate facing the wind, in 2D"),
    ("large-cylinder", "Large cylinder"),
    ("plate-along", "Plate, edge-on"),
    ("airfoil", "Airfoil"),
]


def read_cells(path):
    """Reads an OpenFOAM file with one (x y z) line per cell."""
    cells = []
    reading = False
    with open(path) as file:
        for line in file:
            line = line.strip()
            if line == "(":    # the list starts here
                reading = True
            elif line == ")":  # and ends here, the rest is walls and edges
                break
            elif reading:
                x, y, z = line.strip("()").split()
                cells.append([float(x), float(y), float(z)])
    return cells


figure, rows = plt.subplots(2, 2, figsize=(11, 7), layout="constrained")
for i in range(4):
    shape, title = SHAPES[i]
    axes = rows[i // 2][i % 2]
    end = 80
    if shape in ("plate-along", "airfoil"):
        end = 8000  # these count steps, not time
    folder = f"runs/{shape}-tunnel-transition-mesh1-30hz/{end}"
    centres = read_cells(folder + "/C")
    speeds = read_cells(folder + "/U")

    # only keep the cells near the shape
    x = []
    y = []
    speed = []
    for cell in range(len(centres)):
        cell_x = centres[cell][0]
        cell_y = centres[cell][1]
        if cell_x > -2 and cell_x < 6 and cell_y > -2 and cell_y < 2:
            x.append(cell_x)
            y.append(cell_y)
            speed.append((speeds[cell][0] ** 2 + speeds[cell][1] ** 2) ** 0.5)

    picture = axes.tripcolor(x, y, speed, cmap="viridis", vmin=0, vmax=1.8, shading="gouraud")
    # paint the shape itself on top
    corners, sharp = get_shape(shape.replace("large-", ""))
    axes.fill([corner[0] for corner in corners], [corner[1] for corner in corners], color=DARK)
    axes.set_aspect("equal")
    if i < 2:
        axes.set_xlim(-1, 5)
        axes.set_ylim(-1.7, 1.7)
    else:  # zoom in on the thin ones
        axes.set_xlim(-0.8, 1.9)
        axes.set_ylim(-0.75, 0.75)
    axes.set_title(title)

figure.colorbar(picture, ax=rows, label="Air speed compared to the wind", shrink=0.6, extend="max")
figure.savefig("images/flow.png", dpi=160, bbox_inches="tight")

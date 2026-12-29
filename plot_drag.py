"""Plots the drag of all seven models, measured and simulated, saved as images/drag.png."""
import csv

import matplotlib
matplotlib.use("Agg")  # no window, just save the file
import matplotlib.pyplot as plt

BLUE = "#2a55d6"
LIGHT_BLUE = "#8fa8ee"
ORANGE = "#e0620d"
DARK = "#15171f"
GREY = "#555b6e"

# make the plot look a bit nicer
plt.rcParams.update({
    "font.size": 11, "text.color": DARK, "axes.labelcolor": DARK, "axes.edgecolor": GREY,
    "xtick.color": GREY, "ytick.color": DARK, "axes.spines.top": False,
    "axes.spines.right": False, "axes.grid": True, "axes.grid.axis": "x",
    "grid.color": "#dfe2ea", "axes.axisbelow": True,
})

# from the most drag to the least: (shape, name in the plot, turbulence model to compare with)
SHAPES = [
    ("plate-across", "Plate, facing\nthe wind", "transition"),
    ("large-cylinder", "Large cylinder,\nsmooth", "transition"),
    ("rough-cylinder", "Large cylinder,\nrough", "turbulent"),
    ("small-cylinder", "Small cylinder", "transition"),
    ("plate-along", "Plate, edge-on", "transition"),
    ("airfoil-reversed", "Airfoil,\nbackwards", "transition"),
    ("airfoil", "Airfoil", "transition"),
]


def read(path):
    with open(path) as file:
        return list(csv.DictReader(file))


def simulated(shape, walls, flow):
    """The drag of one simulation at 30 Hz."""
    # the rough cylinder is the big cylinder that is turbulent from the start
    if shape == "rough-cylinder":
        shape = "large-cylinder"
    for row in read("results/simulations.csv"):
        if (row["shape"], row["walls"], row["flow"], row["mesh"], row["hz"]) == (shape, walls, flow, "1", "30"):
            return float(row["drag"])


figure, axes = plt.subplots(figsize=(9, 6), layout="constrained")
names = []
for i in range(len(SHAPES)):
    shape, name, flow = SHAPES[i]
    names.append(name)
    y = len(SHAPES) - i
    # only name the dots once, or the legend gets seven of each
    label = ["Published", "OpenFOAM, walls far away", "OpenFOAM, in our tunnel", "Our lab"]
    if i > 0:
        label = [None, None, None, None]

    for row in read("reference/published.csv"):
        if row["shape"] == shape:
            axes.plot(float(row["drag"]), y, "D", color="white", markeredgecolor=GREY,
                      markeredgewidth=2, markersize=8, label=label[0])
    axes.plot(simulated(shape, "open", flow), y, "o", color=LIGHT_BLUE, markersize=10, label=label[1])
    axes.plot(simulated(shape, "tunnel", flow), y, "o", color=BLUE, markersize=10, label=label[2])
    for row in read("results/lab.csv"):
        if row["shape"] == shape and row["hz"] == "30":
            axes.plot(float(row["fixed"]), y, "s", color=ORANGE, markersize=9, label=label[3])

axes.set_yticks(range(len(SHAPES), 0, -1), names)
axes.set_xscale("log")
axes.set_xticks([0.01, 0.03, 0.1, 0.3, 1, 3], ["0.01", "0.03", "0.1", "0.3", "1", "3"])
axes.minorticks_off()
axes.set_xlabel("Drag coefficient at 30 Hz (each step to the right is about 3 times more)")
axes.legend(frameon=False, loc="lower right", fontsize=9)
figure.savefig("images/drag.png", dpi=160)

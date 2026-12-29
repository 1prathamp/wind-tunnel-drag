"""Averages the drag from every run and splits it into pressure and friction. Saves it to results/."""
import os

from lab_drag import read_lab, fixed

SKIP = 0.375  # leave out the first part of the run, before the flow has settled


def run_folder(shape, walls, flow, mesh, hz):
    """Where run.sh put this run."""
    return f"runs/{shape}-{walls}-{flow}-mesh{mesh}-{hz}hz"


def read_forces(folder):
    """Reads the time, the pressure drag, the friction drag and the lift from one run."""
    rows = []
    # a run that was stopped and carried on has a folder for each start
    starts = sorted(os.listdir(folder + "/postProcessing/forces"), key=float)
    for start in starts:
        # drop what the earlier start already did past this point
        rows = [row for row in rows if row[0] < float(start)]
        with open(f"{folder}/postProcessing/forces/{start}/forces.dat") as file:
            for line in file:
                if line.startswith("#"):
                    continue
                numbers = []
                for word in line.replace("(", " ").replace(")", " ").split():
                    numbers.append(float(word))
                # time, then pressure x y z, then friction x y z. Speed, density and size are 1,
                # so the drag coefficient is the force divided by a half
                rows.append((numbers[0], numbers[1] / 0.5, numbers[4] / 0.5,
                             (numbers[2] + numbers[5]) / 0.5))
    return rows


def average(rows, column, start, end):
    """The average between two times. The steps aren't equal, so weigh each one by how long it is."""
    total = 0
    time = 0
    for i in range(1, len(rows)):
        if rows[i][0] > start and rows[i][0] <= end:
            step = rows[i][0] - rows[i - 1][0]
            total += (rows[i][column] + rows[i - 1][column]) / 2 * step
            time += step
    return total / time


def shedding(rows, skip):
    """How many times the lift swings per time unit. 0 if it doesn't swing."""
    times = []
    lifts = []
    for row in rows:
        if row[0] > skip:
            times.append(row[0])
            lifts.append(row[3])
    if max(lifts) - min(lifts) < 0.02:
        return 0
    middle = sum(lifts) / len(lifts)
    starts = []
    ready = False
    for i in range(1, len(lifts)):
        # only count a swing if the lift went well below the middle first, so wiggles don't count
        if lifts[i] < middle - 0.25 * (middle - min(lifts)):
            ready = True
        if ready and lifts[i] > middle:
            starts.append(times[i])
            ready = False
    if len(starts) < 3:
        return 0
    return (len(starts) - 1) / (starts[-1] - starts[0])


def test_average():
    """Tries it on a made-up run where I know the answer."""
    rows = [(0, 1.0, 0, 0), (1, 1.0, 0, 0), (3, 3.0, 0, 0)]
    assert average(rows, 1, 0, 3) == (1 * 1 + 2 * 2) / 3


def main():
    test_average()
    lab = {}
    lab_rows = read_lab()
    for row in lab_rows:
        lab[(row["shape"], int(row["hz"]))] = fixed(row, lab_rows)

    lines = ["shape,walls,flow,mesh,hz,pressure_drag,friction_drag,drag,first_half,second_half,strouhal,lab"]
    for name in sorted(os.listdir("runs")):
        folder = "runs/" + name
        if not os.path.exists(folder + "/log.foamPostProcess"):
            print(name, "is not finished, skipping it")
            continue
        front, mesh, hz = name.rsplit("-", 2)
        shape, walls, flow = front.rsplit("-", 2)
        mesh = mesh.replace("mesh", "")
        hz = int(hz.replace("hz", ""))
        rows = read_forces(folder)
        end = rows[-1][0]
        skip = SKIP * end
        pressure = average(rows, 1, skip, end)
        friction = average(rows, 2, skip, end)
        middle = (skip + end) / 2
        halves = []
        for start, stop in [(skip, middle), (middle, end)]:
            halves.append(average(rows, 1, start, stop) + average(rows, 2, start, stop))
        swings = shedding(rows, skip)
        if end > 1000:  # the thin shapes count steps, not time, so nothing can swing
            swings = 0
        # the rough cylinder is the big cylinder that is turbulent from the start
        partner = shape
        if shape == "large-cylinder" and flow == "turbulent":
            partner = "rough-cylinder"
        lines.append(f"{shape},{walls},{flow},{mesh},{hz},{pressure:.4f},{friction:.4f},"
                     f"{pressure + friction:.4f},{halves[0]:.4f},{halves[1]:.4f},"
                     f"{swings:.3f},{lab[(partner, hz)]:.4f}")

    with open("results/simulations.csv", "w") as file:
        for line in lines:
            print(line)
            file.write(line + "\n")


if __name__ == "__main__":
    main()

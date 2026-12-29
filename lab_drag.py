"""Works out the drag coefficients from our lab readings, first the report's way and then with two fixes.

Fix 1. The balance reading has a slope and an offset: real = 1.0103 * reading - 0.0039.
       We subtract the stand from the stand with the model, so the offset cancels out.
       In the report it was added back in, which matters a lot when the drag is tiny.
Fix 2. The airfoil uses the same stand as the small cylinder. But the stand readings in our
       report's airfoil rows are the large cylinder's, number for number, so it looks like a mix-up.
"""

import math

SLOPE = 1.0103
OFFSET = 0.0039
POUND = 4.44822  # newtons
DENSITY = 1.225


def read_lab():
    """Every row of our lab readings, as a list of dictionaries."""
    rows = []
    with open("reference/lab.csv") as file:
        names = next(file).strip().split(",")
        for line in file:
            words = line.strip().split(",")
            row = {"shape": words[0]}
            for i in range(1, len(words)):
                row[names[i]] = float(words[i])
            rows.append(row)
    return rows


def coefficient(pounds, row):
    """Turns a force in pounds into a drag coefficient."""
    force = pounds * POUND
    return force / (0.5 * DENSITY * row["speed_m_s"] ** 2 * row["area_m2"])


def report_way(row):
    return coefficient(SLOPE * (row["stand_and_model_lb"] - row["stand_lb"]) + OFFSET, row)


def fixed(row, rows):
    """The same, without the offset and with the right stand."""
    stand = row["stand_lb"]
    if row["shape"].startswith("airfoil"):
        for other in rows:
            if other["shape"] == "small-cylinder" and other["hz"] == row["hz"]:
                stand = other["stand_lb"]
    return coefficient(SLOPE * (row["stand_and_model_lb"] - stand), row)


def without_walls(drag, width):
    """What a cylinder's drag would be with no walls. Formula by Allen and Vincenti (1944)."""
    blocked = width / 0.3048  # our tunnel is 12 inches high
    speed_up = 1 + math.pi ** 2 / 12 * blocked ** 2 + drag * blocked / 4
    return drag / speed_up ** 2


def main():
    rows = read_lab()
    with open("results/lab.csv", "w") as file:
        file.write("shape,hz,reynolds,report,fixed,without_walls\n")
        for row in rows:
            report = report_way(row)
            # if this isn't the number in our report, I typed something in wrong
            assert abs(report - row["drag_coefficient_in_report"]) < 0.0002, row
            reynolds = DENSITY * row["speed_m_s"] * row["length_m"] / 0.00001813
            drag = fixed(row, rows)
            line = f"{row['shape']},{row['hz']:.0f},{reynolds:.0f},{report:.4f},{drag:.4f},"
            if "cylinder" in row["shape"]:
                line += f"{without_walls(drag, row['length_m']):.4f}"
            print(line)
            file.write(line + "\n")


if __name__ == "__main__":
    main()

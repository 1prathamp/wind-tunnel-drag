# Drag of seven shapes in a wind tunnel

A plate, three cylinders and an airfoil, simulated in OpenFOAM and compared with my team's own wind tunnel measurements. For the plate held edge-on, the simulation is within 15% of our lab, and it shows that about 95% of the drag comes from pressure and not from friction. For the plate that faces the wind it fails: 7.0 against our 2.55. Going back over the lab data, I also found two likely mistakes in our own math, and they matter most for the airfoil.

![Drag of all seven shapes in our lab, in the simulation and in published data](images/drag.png)

## Question

In a fluid mechanics lab at Purdue, my team put seven models on a force balance and measured their drag at five wind speeds. The drag coefficient, CD, is the drag divided by ½ρV² and by the size of the model. It went from about 0.03 for the airfoil to 2.5 for the plate that faces the wind. I wanted to know:

1. Does a simulation of the same shapes, in the same tunnel, give the same drag?
2. How much of the drag is pressure and how much is friction? The balance only gives the total.
3. The larger cylinders and the plate blocked 29% of the tunnel's height. How much do the walls change?

## Setup

| Setting | Value | Why |
| --- | --- | --- |
| Shapes | Plate facing the wind and edge-on, two cylinders, airfoil forwards and backwards | The same models as in the lab |
| Airfoil shape | NACA 0012 | A guess. Nobody wrote down which airfoil it was |
| Wind | 20.0 m/s, our 30 Hz fan setting. Three shapes also at 6.3 m/s (10 Hz) | Our fastest and slowest speed |
| Reynolds number | 17,000 for the small cylinder, about 120,000 for the plate and large cylinder, 161,000 for the airfoil | Same as the lab |
| Walls | 6 inches above and below, or 20 times the size of the shape | The first is our tunnel. The second is almost open air |
| Turbulence model | k-omega SST with transition, or without | The first can start out laminar. The second is turbulent from the start, which I used to stand in for the rough cylinder |
| Mesh | 2D, 18,000 to 52,000 cells | Checked against finer or coarser meshes |
| Time | Plate facing the wind and cylinders: 80 time units, averaged over the last 50. Thin shapes: one steady answer | The wide shapes shed big swirls and the thin ones don't |
| Incoming turbulence | 1% | A guess. We did not measure it |

## Two likely mistakes in our lab report

While checking our numbers I could rebuild every drag coefficient in our report, which also showed me two problems in how we got them.

1. **The calibration offset.** The balance has a slope and an offset: real force = 1.0103 × reading - 0.0039 lb. We always subtract the stand on its own from the stand with the model, so the offset cancels out. In the report it was added back in as +0.0039 lb.
2. **The airfoil's stand.** The airfoil uses the same stand as the small cylinder. But the stand readings in the report's airfoil rows are the large cylinder's, number for number. It looks like a mix-up when the table was filled in, but I can't prove it.

For the shapes with a lot of drag this hardly matters. For the thin ones it does:

| | In our report, 10 Hz | Fixed, 10 Hz | In our report, 30 Hz | Fixed, 30 Hz |
| --- | --- | --- | --- | --- |
| Airfoil | 0.052 | 0.021 | 0.035 | 0.030 |
| Airfoil, backwards | 0.073 | 0.042 | 0.047 | 0.041 |
| Plate, edge-on | 0.087 | 0.068 | 0.077 | 0.075 |
| Large cylinder | 1.385 | 1.366 | 1.432 | 1.430 |

It also changes a conclusion. In the report, the airfoil's drag coefficient drops steadily as the wind gets faster. With the fixes it stays at about 0.030 from 15 to 30 Hz, and the 10 Hz value is lower. All lab numbers below are the fixed ones.

## Results

At 30 Hz, in our tunnel:

| Shape | Our lab | OpenFOAM in our tunnel | OpenFOAM, walls far away | Published | Pressure's share of the drag |
| --- | --- | --- | --- | --- | --- |
| Plate facing the wind | 2.55 | 6.99 | 3.31 | about 2.0 | 100% |
| Large cylinder, smooth | 1.43 | 1.02 | 1.01 | 1.23 | 99% |
| Large cylinder, rough | 1.11 | 1.22 | 0.74 | | 98% |
| Small cylinder | 0.95 | 0.87 | 0.82 | 1.13 | 98% |
| Plate, edge-on | 0.075 | 0.064 | 0.064 | | 95% |
| Airfoil, backwards | 0.041 | 0.029 | 0.028 | about twice the forward one | 72% |
| Airfoil | 0.030 | 0.012 | 0.012 | 0.010 | 58% |

The published values are for open air. The plate, the cylinders and the airfoil are from four different sources, listed below, and not all at our exact speed. The pressure shares are from the simulation in our tunnel.

**The edge-on plate is not a friction story.** Our report says its drag is mostly friction. In the simulation, friction is only 0.003 of the 0.064. The plate is 5.4 mm thick with square edges, so the air hits a small wall at the front and leaves a small wake at the back, and that makes nearly all of the drag. The lab agrees: 0.075 is far more than friction alone could give. At 10 Hz the match is closer still, 0.065 against 0.068.

**The plate facing the wind fails.** The simulation gives 2.7 times the drag we measured. The likely reason is that it is 2D. In a flat simulation, the swirls behind the plate stay perfectly lined up along its whole width and pull on it much harder than real ones. Najjar and Vanka (1995) found the same thing: their 2D plate had far more drag than experiments. The walls make it worse, because the plate blocks 29% of the tunnel. Even with the walls far away my drag was still climbing at the end, from 2.7 in the first half of the averaging to 3.9 in the second, so I don't trust either number. For this shape, believe the lab.

**The cylinders are in between.** The simulation is 8% low for the small one, 29% low for the smooth large one and 10% high for the rough one. It gets one trend right: with a turbulent start the drag in open air drops, from 1.01 to 0.74, which is the same direction as our rough cylinder.

**The walls.** The simulation doesn't give one clear answer: nothing for the smooth large cylinder, but 65% more drag for the turbulent one. A formula from 1944 for exactly this problem (Allen and Vincenti) says our 1.43 would be 1.04 without the walls, and the rough cylinder's 1.11 would be 0.84. The simulation in open air gives 1.01 and 0.74.

**The airfoil has too much drag in our lab.** At 30 Hz we measured 2.4 times what the simulation gives, and the simulation is close to the published value. Our model was only 11.75 inches wide in an 18 inch tunnel, so it had two free ends, and the simulation has none. It may also be a different airfoil, or have a rough surface. At 10 Hz both give 0.021, but I would not read much into that. The drag there was 0.004 lb, and the balance only shows steps of 0.001.

**Backwards is worse, as it should be.** Turning the airfoil around raises the drag by 38% in our lab and by 2.4 times in the simulation. Published measurements at a much higher speed say about 2 times.

![Air speed around four of the shapes](images/flow.png)

*One moment of each run. Yellow is fast air and dark is slow air. The top two shapes shed swirls, and the bottom two are zoomed in.*

## Check

**Published data.** The airfoil is 19% above a published calculation for the NACA 0012. The cylinders are 18% to 27% below measurements when the walls are far away. The plate facing the wind is 65% too high.

**The mesh.** With cells 0.7 times as big, the airfoil doesn't change, the edge-on plate changes by 1% and the backwards airfoil by 4%. With cells 1.4 times as big, the large cylinder in our tunnel goes from 1.02 to 0.98.

**Settling.** The thin shapes settled completely. The two halves of the averaging time agree within 6% for the small cylinder and 11% for the large one. They don't agree for the plate that faces the wind.

All the numbers are in [results/](results).

## Runs that went wrong

1. **The runs that would have taken days.** I packed very thin cells around the sharp corners of the plates and the airfoil. The time steps got so small that one run would have needed more than 10 hours. Fix: thicker cells on the plate that faces the wind, because it has almost no friction anyway, and a steady solver for the thin shapes.
2. **The script I edited while it was running.** Five runs crashed right after their mesh was done, because I saved a change to `run.sh` while it was still working. Fix: run from a copy.
3. **The plate that got 2.7 times too much drag.** That one is not fixed. See above.

## What I learned

The balance reading was never the problem. A 0.0039 lb offset is nothing for a cylinder with 3 lb of drag, but it is almost the whole airfoil at 10 Hz. Next time I will check the smallest number first.

Not tested: the real airfoil shape, the free ends of the models, real surface roughness and the real turbulence in the tunnel.

## Run it yourself

You need OpenFOAM 14, gmsh and Python with Matplotlib. The whole set took about 6 hours on 8 processor cores.

```bash
. /opt/openfoam14/etc/bashrc
./run_all.sh              # or one case: ./run.sh plate-along tunnel transition
python3 lab_drag.py
python3 compare.py
python3 plot_drag.py
python3 plot_flow.py
```

## Credits

The lab measurements were made by our lab team: Benton Struchtemeyer, Ian Ristad, Shabkaad Ahmed, Karna Gajjar and me. The simulations and this comparison are my own follow-up. The lab report and manual are not included.

## References

- F. M. Najjar and S. P. Vanka, "Effects of intrinsic three-dimensionality on the drag characteristics of a normal flat plate", *Physics of Fluids* 7, 2516–2518 (1995). I read about it in [Tian (2019)](https://arxiv.org/abs/1906.10578), not in the original.
- C. C. Critzos, H. H. Heyson and R. W. Boswinkle, [Aerodynamic characteristics of NACA 0012 airfoil section at angles of attack from 0° to 180°](https://ntrs.nasa.gov/citations/19930084501), NACA TN 3361 (1955). For the backwards airfoil and the flat plate.
- R. E. Sheldahl and P. C. Klimas, *Aerodynamic characteristics of seven symmetrical airfoil sections through 180-degree angle of attack*, Sandia report SAND80-2114 (1981).
- C. Norberg, *Effect of Reynolds number and a low-intensity freestream turbulence on the flow around a circular cylinder*, Chalmers University (1987). Pressure drag at Re 8,000.
- B. Cantwell and D. Coles, "An experimental study of entrainment and transport in the turbulent near wake of a circular cylinder", *Journal of Fluid Mechanics* 136, 321–374 (1983).
- H. J. Allen and W. G. Vincenti, [Wall interference in a two-dimensional-flow wind tunnel, with consideration of the effect of compressibility](https://ntrs.nasa.gov/citations/19930091861), NACA Report 782 (1944).

## License

The code is under the [MIT License](LICENSE).

#!/bin/bash
# Makes the mesh and runs one simulation.
# How to use it:  ./run.sh large-cylinder tunnel transition        (shape, walls, turbulence model)
#                 ./run.sh large-cylinder tunnel transition 0.7    (same, but with smaller cells)
#                 ./run.sh airfoil tunnel transition 1 10          (same, but at 10 Hz and not 30)
# The shapes: small-cylinder large-cylinder plate-along plate-across airfoil airfoil-reversed
# If a run gets stopped, the same command carries on from the last save.
# Load OpenFOAM first:  . /opt/openfoam14/etc/bashrc

# if anything goes wrong, stop right there
set -e

shape=$1
walls=$2
flow=$3
mesh=${4:-1}
hz=${5:-30}

# the drawing to use, and how long the shape is in meters (wide, for the cylinders and the standing plate)
case $shape in
    small-cylinder)   drawing=cylinder;     size=0.0126492 ;;
    large-cylinder)   drawing=cylinder;     size=0.0889 ;;
    plate-along)      drawing=$shape;       size=0.0889 ;;
    plate-across)     drawing=$shape;       size=0.089154 ;;
    airfoil)          drawing=$shape;       size=0.1190625 ;;
    airfoil-reversed) drawing=$shape;       size=0.1190625 ;;
    *) echo "Tell me what to run, like this: ./run.sh large-cylinder tunnel transition"; exit 1 ;;
esac

# the air speed we measured at 10 and 30 Hz
if [ "$hz" = 10 ]; then
    speed=6.2597
elif [ "$hz" = 30 ]; then
    speed=20.0408
else
    echo "I only have 10 and 30 Hz"
    exit 1
fi

# our tunnel is 12 inches high, so the walls are 0.1524 m from the middle. open moves them far away
if [ "$walls" = tunnel ]; then
    half=$(python3 -c "print(round(0.1524 / $size, 4))")
elif [ "$walls" = open ]; then
    half=20
else
    echo "The second word should be tunnel or open"
    exit 1
fi

# turbulent is turbulent from the very front. transition can start out laminar
if [ "$flow" = turbulent ]; then
    model=kOmegaSST
elif [ "$flow" = transition ]; then
    model=kOmegaSSTLM
else
    echo "The third word should be turbulent or transition"
    exit 1
fi

# go to the folder this script is in. Every run gets its own folder
cd "$(dirname "$0")"
folder=${RUNS:-runs}/$shape-$walls-$flow-mesh$mesh-${hz}hz

# make the mesh, unless that's already done
if [ ! -e "$folder/mesh_done" ]; then
    rm -rf "$folder"
    mkdir -p "$folder"
    cp -r case/* "$folder"
    # the thin shapes don't shed big swirls, so one steady answer is enough for them
    case $shape in
        plate-along|airfoil*) cp -r steady/* "$folder" ;;
    esac
    python3 make_mesh.py $drawing $half $mesh "$folder/shape.geo"
    cd "$folder"
    # density 1.225, viscosity 0.00001813
    re=$(python3 -c "print(round(1.225 * $speed * $size / 0.00001813))")
    sed -i "s/^Re .*/Re $re;/" constant/physicalProperties
    sed -i "s/model .*/model $model;/" constant/momentumTransport
    # each step saves what it prints in a log file, handy when something breaks
    gmsh -3 -format msh2 shape.geo -o shape.msh > log.gmsh
    gmshToFoam shape.msh > log.gmshToFoam
    # gmsh doesn't know what a wall is, so tell OpenFOAM
    foamDictionary constant/polyMesh/boundary -entry entry0/body/type -set wall > log.boundary
    foamDictionary constant/polyMesh/boundary -entry entry0/frontAndBack/type -set empty >> log.boundary
    checkMesh > log.checkMesh
    # cut the mesh into 2 pieces, so 2 processor cores can share the work
    decomposePar > log.decomposePar
    rm shape.msh
    touch mesh_done
    cd - > /dev/null
fi

cd "$folder"
# solve the flow. This is the slow part. >> adds to the log if the run was stopped before
mpirun --bind-to none -np 2 foamRun -parallel >> log.foamRun
# glue the 2 pieces back together, then delete them
reconstructPar -latestTime > log.reconstructPar
rm -r processor*
# where each cell is and how fast the flow spins there, for the picture
foamPostProcess -solver incompressibleFluid -latestTime -funcs '(writeCellCentres vorticity)' > log.foamPostProcess
echo "$folder done"

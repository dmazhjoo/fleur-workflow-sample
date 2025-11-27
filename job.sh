#!/bin/bash -x
#SBATCH --job-name=fleur_relax
#SBATCH --partition=<partition>
#SBATCH --account=<account>
#SBATCH --nodes=<nodes>
#SBATCH --ntasks-per-node=<ntasks>
#SBATCH --time=24:00:00
#SBATCH --output=job-out.%j
#SBATCH --error=job-err.%j

# This script performs a structural  optimization using FLEUR v26f.

module load <MPI_module>
module load <compiler_module>

FLEUR=/path/to/fleur.x
MAX_STEPS=20

for (( step=1; step<=$MAX_STEPS; step++ )); do
    echo "Relaxation Step $step"

    srun $FLEUR

    if grep -q "GEO: new inp created !" out; then
        echo "Relaxation converged at step $step"
        break
    fi

    if [ ! -f inp_new ]; then
        echo "inp_new not found!"
        exit 1
    fi

    cp out "out_${step}"
    cp forces.dat "forces_${step}"

    mv inp_new inp
    rm -f wkf2 broyd* stars cdn* pot* eig* tma*
done

echo "Relaxation finished."

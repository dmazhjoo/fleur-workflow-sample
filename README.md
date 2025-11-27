Analysis and HPC Workflow with FLEUR

This repository includes example scripts and notebooks to demonstrate the workflow for generating FLEUR inputs, selecting HPC nodes, running calculations, and analyzing results for multiple properties:

    Dzyaloshinskii-Moriya interaction (DMI) analysis
    Spin polarization analysis
    3D structure visualization using Blender (from .pdb) 


## Project Structure

- **`inp_generator.ipynb`** : Generates input files for FLEUR for different material configurations.  
- **`HPC_nodes.ipynb`** : Estimates optimal HPC nodes for given k-points to maximize efficiency.  
- **`bash_scripts/`** : Contains an example bash script (`job.sh`) for running **structural relaxation** of materials using FLEUR on HPC clusters.  
- **`analysis/`** : Contains analysis notebooks:  
  - `DMI_analysis.ipynb` – Reads FLEUR output (`eigsso`), calculates Dzyaloshinskii-Moriya interaction (DMI), and generates plots.  
  - `SpinPolarization_analysis.ipynb` – Reads the spin density matrix, calculates the spin-polarized components, and visualizes inplane spin-polarization.
- **`plots/`** : Folder for plots generated from real calculation data.  
- **`visualization/`** :  
  - Contains Blender files or Python scripts for converting `.pdb` files (from VESTA) to Blender.  
  - Includes a final 3D structure figure, optimized using Blender’s built-in functions.  

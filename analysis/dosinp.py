import numpy as np

def read_dosinp(filepath, start_line, nk, ne, nlines_per_eigen=5):
    """
    Read dosinp files for DOS of up/down spins
    dos : DOS values for each layer.
    """
    
    kpts, dos = [], []

    with open(filepath) as f:
        lines = f.readlines()

    for k in range(nk):
        pos_k = start_line + k + nlines_per_eigen * ne * k 
        
        data = lines[pos_k].split()
        k_x, k_y = float(data[0].replace('D','E')), float(data[1].replace('D','E'))
        kpts.append(-k_y if k_x <= k_y else k_x)

        
        dos_k = []
        for e in range(ne):
            dos_block = lines[pos_k + 1 + e*nlines_per_eigen : pos_k + 1 + (e+1)*nlines_per_eigen]
            dos_e = [float(x.replace('D','E')) for line in dos_block for x in line.split()]
            dos_k.append(dos_e)

        dos.append(dos_k)

    return np.array(kpts), np.array(dos)


import numpy as np
import matplotlib.pyplot as plt
import h5py as h5

with h5.File('output.h5') as f:
    guard_ids = list(f['guards'].keys())
    #print(f['points'].keys())
    #pt2 = f['points/pt2'][:]
    #pt12 = f['points/pt12'][:]
    t = f['t'][:]
    data = f['datablock'][:]

    guards = []
    for gid in guard_ids:
        task = 'guards/'+gid
        guards.append(f[task][()])


for i, ti in enumerate(t):
    print(i)
    for z in data[i,:]:
        plt.plot(np.real(z), np.imag(z), 'ok')
    for z in guards:
        plt.plot(np.real(z), np.imag(z), 'or')
    plt.title(f't={ti}')
    # plt.xlim(-0.5, 1.5)
    # plt.ylim(-0.5, 1.5)
    #plt.aspect(1)
    plt.savefig(f'frames/frame_{i:05}.png')
    plt.close()

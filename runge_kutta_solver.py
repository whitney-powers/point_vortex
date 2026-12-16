import numpy as np
import csv
import argparse
import h5py as h5


parser=argparse.ArgumentParser()
parser.add_argument('-dt', "--timestep", type=float, help="timestep size in simulation units")
parser.add_argument('-e', "--end_time", type=float, help="end time in simulation units")
parser.add_argument('-ei', "--end_iter", type=int, help="maximumum number of timesteps to take, defaults to infinite")
parser.add_argument('-i', "--input", type=str, help="input file")
parser.add_argument('-c', "--cadence", type=int, help="output cadence in number of iterations")
args = parser.parse_args()

if args.timestep is not None:
    dt = args.timestep
else:
   dt = 0.001
if args.end_time is not None:
    t_end = args.end_time
else:
    t_end = 10
if args.end_iter is not None:
    max_iter = args.end_iter
else:
    max_iter=np.inf
if args.input is not None:
    in_file = args.input
else:
    raise ValueError("input file must be specified")
if args.cadence is not None:
    cadence = args.cadence
else:
    cadence = 10



def compute_slopes(points, guards, w, wg):
    # takes positions of active points and fixed guards
    # returns array of all slopes
    dz = np.zeros(len(points), dtype=np.complex128)
    for i in range(len(points)):
        for j in range(len(points)):
            if i != j:
                dz[i] += np.conj( 1/(2*np.pi*1j) * w[j] / (points[i]-points[j]))
        for j, g in enumerate(guards):
            dz[i] += np.conj( 1/(2*np.pi*1j) * wg[j] / (points[i] - g))
    return(dz)


def take_step(z, zg, h, w, wg):
    
    k1 = h*compute_slopes(z,zg, w,wg)
    k2 = h*compute_slopes(z + (k1/2), zg, w,wg)
    k3 = h*compute_slopes(z + (k2/2), zg, w,wg)
    k4 = h*compute_slopes(z + k3, zg, w,wg)
    
    z_next = z + (k1+2*k2+2*k3+k4)/6
    return(z_next)


points=[]
guards=[]


points=[]
guards=[]
with open(in_file, 'r') as csvfile:
    reader = csv.DictReader(csvfile)
    for row in reader:
        if row['guard']=='True':
            guards.append(row)
        else:
            points.append(row)
            
z = np.empty(len(points),dtype=np.complex128)
w = np.empty(len(points),dtype=np.float64)
for i,p in enumerate(points):
    z[i] = float(p['x']) +(1j)*float(p['y'])
    w[i] = float(p['vorticity'])
    print(p['id'], w[i], 'point')
zg = np.empty(len(guards),dtype=np.complex128)
wg = np.empty(len(guards),dtype=np.float64)
for i,p in enumerate(guards):
    zg[i] = float(p['x']) +(1j)*float(p['y'])
    wg[i] = float(p['vorticity'])
    print(p['id'], w[i], 'guard')


t=0

t_array=[0]

data = z
print(data)



i = 0

t+=dt
i+=1
z = take_step(z,zg, dt, w,wg)
data = np.vstack((data,z))
t_array.append(t)

while (t<t_end and i<max_iter):
    i+=1
    t += dt
    z = take_step(z,zg, dt, w,wg)
    if i%cadence==0:
        print(f'step {i}. t={t}')
        t_array.append(t)
    
        data = np.concatenate((data, [z]), axis=0)

print(np.shape(data))

print(data[-1,:])
with h5.File('output.h5', 'w') as f:
    f.create_dataset("t", data=t_array)
    f.create_dataset("dt", data=dt)
    pts = f.create_group('points')
    grds = f.create_group('guards')
    
    
    for i in range(len(points)):
        pts.create_dataset(f'pt{points[i]['id']}', data = data[:,i])
    for i, g in enumerate(guards):
        grds.create_dataset(f'grd{g['id']}', data = zg[i])

    f.create_dataset('datablock', data=data)
    
with open('checkpoint.csv', 'w', newline='') as csvfile:
    writer = csv.writer(csvfile, delimiter=',')
    writer.writerow(['id', 'x', 'y', 'vorticity', 'guard'])
    for g in guards:
        writer.writerow([g['id'], g['x'], g['y'],1,True])
    for i, p in enumerate(points):
        writer.writerow([p['id'], np.real(z[i]), np.imag(z[i]), 1, False])



    



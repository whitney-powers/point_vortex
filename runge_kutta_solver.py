import numpy as np
import csv
import argparse

parser=argparse.ArgumentParser()
parser.add_argument('-dt', "--timestep", type=float, help="timestep size in simulation units")
parser.add_argument('-e', "--end-time", type=float, help="end time in simulation units")
parser.add_argument('-ei', "--end-iter", type=int, help="maximumum number of timesteps to take, defaults to infinite")
parser.add_arguemtn('-i', "--input", type=str, help="input file")
parser.parse_args()

def compute_slopes(points, guards):
    # takes positions of active points and fixed guards
    # returns array of all slopes
    dz = np.zeros(len(points), dtype=np.complex128)
    for i in range(len(points)):
        for j in range(len(points)):
            if i != j:
                dz[i] += np.conj( 1/(2*np.pi*1j) * 1 / (z[i]-z[j]))
        for g in guards:
            dz[i] += np.conj( 1/(2*np.pi*1j) * 1 / (z[i] - g))
    return(dz)


def take_step(z, zg, h):
    n = len(points)
    k1 = h*compute_slopes(z,zg)
    k2 = h*compute_slopes(z + (k1/2), zg)
    k3 = h*compute_slopes(z + (k2/2), zg)
    k4 = h*compute_slopes(z + k3, zg)
    
    z_next = z + (k1+2*k2+2*k3+k4)/6
    return(z_next)


points=[]
guards=[]


points=[]
guards=[]
with open('test_grid.csv', 'r') as csvfile:
    reader = csv.DictReader(csvfile)
    for row in reader:
        if row['guard']=='True':
            guards.append(row)
        else:
            points.append(row)
            
z = np.empty(len(points),dtype=np.complex128)
for i,p in enumerate(points):
    z[i] = float(p['x']) +(1j)*float(p['y'])
zg = np.empty(len(guards),dtype=np.complex128)
for i,p in enumerate(guards):
    zg[i] = float(p['x']) +(1j)*float(p['y'])




dt = 0.0001

t=0

t_array=[]
data= np.empty((1,len(points)))

data = z
print(data)


t_end = 10
i = 0

t+=dt
i+=1
z = take_step(z,zg, dt)
data = np.vstack((data,z))
t_array.append(t)

while t<t_end:
    i+=1
    if i%10==0:
        print(f'step {i}. t={t}')
    t += dt
    t_array.append(t)
    z = take_step(z,zg, dt)
    data = np.concatenate((data, [z]), axis=0)

print(np.shape(data))

print(data[-1,:])

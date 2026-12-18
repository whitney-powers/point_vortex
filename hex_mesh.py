#Creates hexagonal grid of vortices, perturbs the i,jth point by some ammount
#Vortices at the outer edges are marked as 'guards'
#Non-uniform vortex strength not implimented
#Corners can have a triangle of guard vortices, may be an issue


import numpy as np
import csv

nx = 5
ny = 5

pert_id = [3,3]
pert_dx = 0.1


point_cords=[]

    
suppress = [[0,0],[4,0], [4,1], [4,3], [0,4],[4,4]]

for i in range(nx):
    for j in range(ny):
        g=False
        #if i==0 or i==(nx-1) or j==0 or j==(ny-1):
        #    g=False
        if [i,j]==pert_id:
            dx=pert_dx
        
        if [i,j] in suppress:
            print(i,j, 'suppressed')
        else:
            print(i,j, 'allowed')
            dx=0
        
            point_cords.append({'x':i+(j%2)*0.5+dx, 'y':np.sqrt(3)/2*j, 'guard': g, 'omega':1})

            point_cords.append({'x':i+(j%2)*0.5 + 0.5, 'y':np.sqrt(3)/2*j + np.sqrt(3)/6, 'guard': g, 'omega':-0.5})
            point_cords.append({'x':i+(j%2)*0.5 + 0.5, 'y':np.sqrt(3)/2*j - np.sqrt(3)/6, 'guard': g, 'omega':-0.5})
        

with open('test_grid.csv', 'w', newline='') as csvfile:
    writer = csv.writer(csvfile, delimiter=',')
    writer.writerow(['id', 'x', 'y', 'vorticity', 'guard'])
    for i,p in enumerate(point_cords):
        print(i,p)
        writer.writerow([i,p['x'],p['y'],p['omega'],p['guard']])

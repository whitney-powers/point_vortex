import numpy as np
import dedalus.public as d3
import csv
import logging
logger = logging.getLogger(__name__)


class vortex_solver:
    def __init__(self,size, interval, points, guards):
        self.ncc_cutoff=1e-3
        self.tolerance=1e-10
        self.tcoord=d3.Coordinate('t')
        self.dist=d3.Distributor(self.tcoord, dtype=np.float64)
        self.tbasis=d3.Chebyshev(self.tcoord, size=size, bounds=(0,interval), dealias=3/2)

        

        
        

    def load_guards(self):
        self.Gg = []
        self.xg = []
        self.yg = []

        for g in guards:
            self.Gg.append(float(g['vorticity']))
            self.xg.append(float(g['x']))
            self.yg.append(float(g['y']))

    def load_point_vorticity(self):
        self.Gp= []
        for p in points:
            self.Gp.append(float(p['vorticity']))

    def build_vars(self):
        self.x=[None]*len(points)
        self.y=[None]*len(points)
        self.taux=[None]*len(points)
        self.tauy=[None]*len(points)

        for i, p in enumerate(points):
            self.x[i] = self.dist.Field(name=f'x{p['id']}', bases=self.tbasis)
            self.y[i] = self.dist.Field(name=f'y{p['id']}', bases=self.tbasis)
            self.taux[i] = self.dist.Field(name=f'taux{p['id']}')
            self.tauy[i] = self.dist.Field(name=f'tauy{p['id']}')

        self.variables = self.x+self.y+self.taux+self.tauy
    def write_equations(self):
        dt = lambda A: d3.Differentiate(A, self.tcoord)
        self.lift_basis = self.tbasis.derivative_basis(1)
        

        lift = lambda A: d3.Lift(A, self.lift_basis, -1)
        pi = np.pi
        self.problem = d3.NLBVP(self.variables, namespace=locals())        
        for i, p in enumerate(points):
            
            eqnx = f'dt(self.x[{i}]) + Lift(self.taux[{i}], self.lift_basis, -1) = 0 '
            print(eqnx)
            eqny = f'dt(self.y[{i}]) +lift(self.tauy[{i}]) = 0 '
            for k in range(len(points)):
                if k!=i:
                    eqnx += f'- (1/(2*pi) * self.Gp[{k}] * (self.y[{i}]-self.y[{k}]) / ((self.y[{i}]-self.y[{k}])**2 +(self.x[{i}]-self.x[{k}])**2) )'
                    eqny += f'+ (1/(2*pi) * self.Gp[{k}] * (self.x[{i}]-self.x[{k}]) / ((self.y[{i}]-self.y[{k}])**2 +(self.x[{i}]-self.x[{k}])**2) )'
                    for k in range(len(guards)):
                        eqnx += f'- (1/(2*pi) * self.Gg[{k}] * (self.y[{i}]-self.yg[{k}]) / ((self.y[{i}]-self.yg[{k}])**2 +(self.x[{i}]-self.xg[{k}])**2) )'
                        eqny += f'+ (1/(2*pi) * self.Gg[{k}] * (self.x[{i}]-self.xg[{k}]) / ((self.y[{i}]-self.yg[{k}])**2 +(self.x[{i}]-self.xg[{k}])**2) )'
            bcx = f'self.x[{i}](t=0) = {p['x']}'

            bcy = f'self.y[{i}](t=0) = {p['y']}'
            
            self.problem.add_equation(eqnx)
            self.problem.add_equation(eqny)
            self.problem.add_equation(bcx)
            self.problem.add_equation(bcy)
            
    def initial_guess(self):
        # constant position
        # TO DO: Try linear, given inital conditions we know all the velocities
        for i, p in enumerate(points):
            self.x[i]['g'] = float(p['x'])
            self.y[i]['g'] = float(p['y'])


    def run_nlbvp_step(self):
        i = 0
        max_iter = 100
        solver = self.problem.build_solver(ncc_cutoff=self.ncc_cutoff)
        pert_norm=np.inf
        while pert_norm > self.tolerance :
            i+=1
            solver.newton_iteration()
            pert_norm = sum(pert.allreduce_data_norm('c', 2) for pert in solver.perturbations)
            logger.info(f'Perturbation norm: {pert_norm:.3e}')

            if i >= max_iter:
                raise ConvergenceError("Maximum iterations exceeded")
    def update_points(self):
        for i, p in enumerate(points):
            p['x'] = x[i]['g'][-1]
            p['y'] = y[i]['g'][-1]



points=[]
guards=[]
with open('test_grid.csv', 'r') as csvfile:
    reader = csv.DictReader(csvfile)
    for row in reader:
        if row['guard']=='True':
            guards.append(row)
        else:
            points.append(row)


solver = vortex_solver(8,1,points, guards)

solver.load_guards()
solver.load_point_vorticity()
solver.build_vars()

solver.write_equations()
solver.initial_guess()
solver.run_nlbvp_step()
solver.update_points()

import numpy as np
import dedalus.public as d3
import csv
import logging
logger = logging.getLogger(__name__)


class vortex_solver:
    def __init__(size, interval):
        self.ncc_cutoff=1e-3
        self.tolerance=1e-10
        self.tcoord=d3.Coordinate('t')
        self.dist=d3.Distributor(tcoord, dtype=np.float64)
        self.tbasis=d3.Chebyshev(tcoord, size=size, bounds=(0,interval), dealias=3/2)

        dt = lambda A: d3.Differentiate(A, tcoord)

        self.lift_basis = self.tbasis.derivative_basis(1)
        lift = lambda A: d3.Lift(A, self.lift_basis, -1)

    def load_guards(guards):
        Gg = []
        xg = []
        yg = []

        for g in guards:
            Gg.append(float(g['vorticity']))
            xg.append(float(g['x']))
            yg.append(float(g['y']))

    def load_point_vorticity(points):
        Gp= []
        for p in points:
            Gp.append(float(p['vorticity']))

    def build_vars(points):
        x=[None]*len(points)
        y=[None]*len(points)
        taux=[None]*len(points)
        tauy=[None]*len(points)

        for i, p in enumerate(points):
            x[i] = dist.Field(name=f'x{p['id']}', bases=tbasis)
            y[i] = dist.Field(name=f'y{p['id']}', bases=tbasis)
            taux[i] = dist.Field(name=f'taux{p['id']}')
            tauy[i] = dist.Field(name=f'tauy{p['id']}')

        self.variables = x+y+taux+tauy
    def write_equations(points, guards):
        self.problem = d3.NLBVP(self.variables, namespace=locals())
        eqnx = f'dt(x[{i}]) +lift(taux[{i}])= 0 '
        eqny = f'dt(y[{i}]) +lift(tauy[{i}]) = 0 '
        for k in range(len(points)):
            if k!=i:
                eqnx += f'- (1/(2*np.pi) * Gp[{k}] * (y[{i}]-y[{k}]) / ((y[{i}]-y[{k}])**2 +(x[{i}]-x[{k}])**2) )'
                eqny += f'+ (1/(2*np.pi) * Gp[{k}] * (x[{i}]-x[{k}]) / ((y[{i}]-y[{k}])**2 +(x[{i}]-x[{k}])**2) )'
                for k in range(len(guards)):
                    eqnx += f'- (1/(2*np.pi) * Gg[{k}] * (y[{i}]-yg[{k}]) / ((y[{i}]-yg[{k}])**2 +(x[{i}]-xg[{k}])**2) )'
                    eqny += f'+ (1/(2*np.pi) * Gg[{k}] * (x[{i}]-xg[{k}]) / ((y[{i}]-yg[{k}])**2 +(x[{i}]-xg[{k}])**2) )'
        bcx = f'x[{i}](t=0) = {p['x']}'
        bcy = f'y[{i}](t=0) = {p['y']}'
        problem.add_equation(eqnx)
        problem.add_equation(eqny)
        problem.add_equation(bcx)
        problem.add_equation(bcy)

    def initial_guess(points):
        for i, p in enumerate(points):
            x[i]['g'] = float(p['x'])
            y[i]['g'] = float(p['y'])

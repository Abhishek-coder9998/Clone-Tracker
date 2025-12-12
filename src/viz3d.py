import matplotlib.pyplot as plt

class Viz3D:
    def __init__(self, figsize=(4,4)):
        plt.ion()
        self.fig = plt.figure(figsize=figsize)
        self.ax = self.fig.add_subplot(111, projection='3d')
        self.ax.set_xlim(-1,1)
        self.ax.set_ylim(-1,1)
        self.ax.set_zlim(-1,1)
        self.ax.set_xticks([])
        self.ax.set_yticks([])
        self.ax.set_zticks([])
        self.ax.set_facecolor('black')

    def update(self, pts3d, connections=None, color=(0.0,1.0,1.0)):
        self.ax.cla()
        self.ax.set_xlim(-1,1)
        self.ax.set_ylim(-1,1)
        self.ax.set_zlim(-1,1)
        self.ax.set_facecolor('black')
        if connections:
            for a,b in connections:
                x_vals = [pts3d[a][0], pts3d[b][0]]
                y_vals = [pts3d[a][1], pts3d[b][1]]
                z_vals = [pts3d[a][2], pts3d[b][2]]
                self.ax.plot(x_vals, y_vals, z_vals, color=color, linewidth=2, alpha=0.8)
        xs = [p[0] for p in pts3d]
        ys = [p[1] for p in pts3d]
        zs = [p[2] for p in pts3d]
        self.ax.scatter(xs, ys, zs, c=[color], s=30, alpha=0.8)
        plt.draw()
        plt.pause(0.001)

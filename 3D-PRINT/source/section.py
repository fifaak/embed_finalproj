import numpy as np, trimesh
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MPoly


def section_plot(items, plane, value, out, xlim=None, ylim=None, title=""):
    """items: list of (trimesh, facecolor, label). plane: 'x','y','z'"""
    normal = {'x': [1, 0, 0], 'y': [0, 1, 0], 'z': [0, 0, 1]}[plane]
    origin = np.array(normal, float) * value
    fig, ax = plt.subplots(figsize=(11, 7.5), dpi=110)
    for m, col, lab in items:
        s = m.section(plane_origin=origin, plane_normal=normal)
        if s is None:
            continue
        for ent in s.entities:
            pts3 = s.vertices[ent.points]
            if plane == 'x':
                pts = pts3[:, [1, 2]]
            elif plane == 'y':
                pts = pts3[:, [0, 2]]
            else:
                pts = pts3[:, [0, 1]]
            ax.add_patch(MPoly(pts, closed=True, facecolor=col, edgecolor='k', lw=0.5, alpha=0.85))
        ax.plot([], [], color=col, lw=6, label=lab)
    ax.set_aspect('equal')
    if xlim: ax.set_xlim(*xlim)
    if ylim: ax.set_ylim(*ylim)
    ax.grid(True, lw=0.3, alpha=0.5)
    ax.set_title(title)
    ax.legend(loc='upper right', fontsize=7)
    fig.tight_layout(); fig.savefig(out); plt.close(fig)
    return out

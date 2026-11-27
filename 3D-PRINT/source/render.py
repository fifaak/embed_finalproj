import os
os.environ.setdefault("PYOPENGL_PLATFORM", "egl")
import numpy as np, trimesh, pyrender, tempfile
from PIL import Image
from build123d import export_stl

_cache = {}


def to_mesh(part, key=None, tol=0.08, ang=0.3):
    if key is not None and key in _cache:
        return _cache[key]
    fd, path = tempfile.mkstemp(suffix=".stl"); os.close(fd)
    export_stl(part, path, tolerance=tol, angular_tolerance=ang)
    m = trimesh.load(path); os.remove(path)
    if key is not None:
        _cache[key] = m
    return m


def look_at(eye, target, up=(0, 0, 1)):
    eye = np.array(eye, float); target = np.array(target, float); up = np.array(up, float)
    f = target - eye; f /= np.linalg.norm(f)
    s = np.cross(f, up)
    if np.linalg.norm(s) < 1e-6:
        s = np.cross(f, (0, 1, 0))
    s /= np.linalg.norm(s)
    u = np.cross(s, f)
    M = np.eye(4); M[:3, 0] = s; M[:3, 1] = u; M[:3, 2] = -f; M[:3, 3] = eye
    return M


def edge_lines(m, angle_deg=25):
    adj = m.face_adjacency
    ang = m.face_adjacency_angles
    e = m.face_adjacency_edges[ang > np.radians(angle_deg)]
    # boundary edges (open meshes) too
    pts = m.vertices[e.reshape(-1)]
    return pts


def render(items, eye, target, out, size=(1100, 800), fov=30, ortho_scale=None, light_from=None, edges=True):
    """items: list of (trimesh, rgba)"""
    scene = pyrender.Scene(bg_color=[0.97, 0.97, 0.98, 1.0], ambient_light=[0.22, 0.22, 0.24])
    for m, col in items:
        mat = pyrender.MetallicRoughnessMaterial(baseColorFactor=col, metallicFactor=0.0, roughnessFactor=0.8, doubleSided=True,
                                                 alphaMode="BLEND" if col[3] < 1 else "OPAQUE")
        scene.add(pyrender.Mesh.from_trimesh(m, material=mat, smooth=False))
        if edges and col[3] >= 0.99:
            pts = edge_lines(m)
            if len(pts):
                lm = pyrender.MetallicRoughnessMaterial(baseColorFactor=(0.18, 0.2, 0.25, 1.0), emissiveFactor=(0.1, 0.1, 0.12))
                prim = pyrender.Primitive(positions=pts.astype(np.float32), mode=1, material=lm)
                scene.add(pyrender.Mesh([prim]))
    if ortho_scale:
        cam = pyrender.OrthographicCamera(xmag=ortho_scale, ymag=ortho_scale * size[1] / size[0], znear=1.0, zfar=3000.0)
    else:
        cam = pyrender.PerspectiveCamera(yfov=np.radians(fov), aspectRatio=size[0] / size[1])
    pose = look_at(eye, target)
    scene.add(cam, pose=pose)
    t = np.array(target, float)
    scene.add(pyrender.DirectionalLight(color=[1, 1, 1], intensity=3.0), pose=look_at(t + np.array([-220, -60, 300]), t))
    scene.add(pyrender.DirectionalLight(color=[1, 0.98, 0.95], intensity=1.6), pose=look_at(t + np.array([240, -220, 90]), t))
    scene.add(pyrender.DirectionalLight(color=[0.9, 0.95, 1], intensity=0.9), pose=look_at(t + np.array([60, 260, -120]), t))
    r = pyrender.OffscreenRenderer(*size)
    color, _ = r.render(scene, flags=pyrender.RenderFlags.RGBA)
    r.delete()
    Image.fromarray(color[:, :, :3]).save(out)
    return out


def grid(paths, out, cols=2):
    ims = [Image.open(p) for p in paths]
    w, h = ims[0].size
    rows = (len(ims) + cols - 1) // cols
    G = Image.new("RGB", (w * cols, h * rows), (255, 255, 255))
    for i, im in enumerate(ims):
        G.paste(im, ((i % cols) * w, (i // cols) * h))
    G.save(out)
    return out

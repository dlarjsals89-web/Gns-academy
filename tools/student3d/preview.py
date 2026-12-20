"""Quick software rasterizer to preview generated meshes (orthographic)."""
import numpy as np
from PIL import Image


def render(bufs, path, yaw=0.0, pitch=0.0, size=(480, 640), bounds=((0, 1.0), (-0.34, 0.34)),
           light=(-0.45, 0.72, 0.55), amb=0.58, bg=(0.965, 0.97, 0.98), cols=1, gap=0.0, zoom=1.0,
           center=None, face_col=None):
    """bufs: list of (Buf, faceBuf or None). Draws them left-to-right."""
    W, H = int(size[0]), int(size[1])
    cols = int(cols); gap = int(gap)
    cy_, sx_ = np.cos(yaw), np.sin(yaw)
    cp, sp = np.cos(pitch), np.sin(pitch)
    R = np.array([[cy_, 0, sx_], [0, 1, 0], [-sx_, 0, cy_]])
    Rx = np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]])
    R = Rx @ R
    out = np.zeros((H, W * cols + gap * (cols - 1), 3), dtype=np.float32)
    out[:] = bg
    l = np.array(light, float); l /= np.linalg.norm(l)
    for ci, (b, fb, bc) in enumerate(bufs):
        P = np.array(b.P); N = np.array(b.N); C = np.array(b.C)
        Pw = P @ R.T; Nw = N @ R.T
        # camera at +z looking -z: screen x = X, y = Y, depth = Z
        (y0, y1), (x0, x1) = (bc if bc else bounds)
        s = (H / (y1 - y0)) * zoom
        cx = W / 2 - ((x0 + x1) / 2) * s
        cyc = H - (-y0) * s if False else H / 2 - ((y0 + y1) / 2) * s
        SX = Pw[:, 0] * s + cx
        SY = H - (Pw[:, 1] * s + cyc)
        Z = Pw[:, 2]
        img = out[:, ci * (W + gap): ci * (W + gap) + W]
        zbuf = np.full((H, W), -1e9, dtype=np.float32)
        img[:] = bg
        dif = np.clip(Nw @ l, 0, 1)
        shade = amb + (1 - amb) * dif
        facing = (Nw[:, 2] > 0).astype(float)
        col = C * (shade[:, None] * 0.72 + 0.28)
        # faces facing away -> dim (double sided lighting with flipped normal)
        col2 = C * ((amb + (1 - amb) * np.clip(-(Nw @ l), 0, 1))[:, None] * 0.72 + 0.28)
        col = np.where(facing[:, None] > 0, col, col2)
        col = np.clip(col, 0, 1)
        tris = np.arange(0, len(P), 3)
        for t0 in tris:
            x = SX[t0:t0 + 3]; y = SY[t0:t0 + 3]; z = Z[t0:t0 + 3]
            minx = max(0, int(np.floor(x.min()))); maxx = min(W - 1, int(np.ceil(x.max())))
            miny = max(0, int(np.floor(y.min()))); maxy = min(H - 1, int(np.ceil(y.max())))
            if maxx < minx or maxy < miny:
                continue
            den = (y[1] - y[2]) * (x[0] - x[2]) + (x[2] - x[1]) * (y[0] - y[2])
            if abs(den) < 1e-9:
                continue
            xs = np.arange(minx, maxx + 1) + 0.5; ys = np.arange(miny, maxy + 1) + 0.5
            xx, yy = np.meshgrid(xs, ys)
            w0 = ((y[1] - y[2]) * (xx - x[2]) + (x[2] - x[1]) * (yy - y[2])) / den
            w1 = ((y[2] - y[0]) * (xx - x[2]) + (x[0] - x[2]) * (yy - y[2])) / den
            w2 = 1 - w0 - w1
            m = (w0 >= 0) & (w1 >= 0) & (w2 >= 0)
            if not m.any():
                continue
            zz = w0 * z[0] + w1 * z[1] + w2 * z[2]
            sub = zbuf[miny:maxy + 1, minx:maxx + 1]
            upd = m & (zz > sub)
            if upd.any():
                sub[upd] = zz[upd]
                img[miny:maxy + 1, minx:maxx + 1][upd] = col[t0]
    im = Image.fromarray((np.clip(out, 0, 1) * 255).astype('uint8'))
    im.save(path)
    return path

"""Leitura e gravação de imagens com o Python do Blender (sem PIL).

As matrizes seguem a convenção de imagem: linha 0 no topo, valores RGBA em 0..1.
"""
import bpy
import numpy as np


def load(path):
    img = bpy.data.images.load(path, check_existing=False)
    w, h = img.size
    px = np.empty(w * h * 4, dtype=np.float32)
    img.pixels.foreach_get(px)
    bpy.data.images.remove(img)
    return px.reshape(h, w, 4)[::-1].copy()


def save(path, rgba, scale=1):
    a = np.asarray(rgba, dtype=np.float32)
    if a.ndim == 2:
        a = np.dstack([a, a, a, np.ones_like(a)])
    elif a.shape[2] == 3:
        a = np.dstack([a, np.ones(a.shape[:2], dtype=np.float32)])
    if scale != 1:
        a = np.repeat(np.repeat(a, scale, axis=0), scale, axis=1)
    h, w = a.shape[:2]
    img = bpy.data.images.new("tmp_save", w, h, alpha=True)
    img.pixels.foreach_set(np.ascontiguousarray(a[::-1]).ravel())
    img.filepath_raw = path
    img.file_format = "PNG"
    img.save()
    bpy.data.images.remove(img)


def luminance(rgba):
    return 0.2126 * rgba[..., 0] + 0.7152 * rgba[..., 1] + 0.0722 * rgba[..., 2]

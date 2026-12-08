"""Lê pixels de um PNG RGB/RGBA de 8 bits, não entrelaçado, só com a biblioteca padrão.

Uso: python3 -I amostrar_png.py <arquivo.png> x,y [x,y ...]
"""
import struct
import sys
import zlib


def ler_png(caminho):
    dados = open(caminho, "rb").read()
    assert dados[:8] == b"\x89PNG\r\n\x1a\n"
    pos, idat = 8, b""
    while pos < len(dados):
        tam, tipo = struct.unpack_from(">I4s", dados, pos)
        corpo = dados[pos + 8 : pos + 8 + tam]
        if tipo == b"IHDR":
            larg, alt, prof, tipo_cor, _, _, entrel = struct.unpack(">IIBBBBB", corpo)
            assert prof == 8 and tipo_cor in (2, 6) and entrel == 0, (prof, tipo_cor, entrel)
            bpp = 3 if tipo_cor == 2 else 4
        elif tipo == b"IDAT":
            idat += corpo
        pos += 12 + tam
    bruto = zlib.decompress(idat)
    passo = larg * bpp
    linhas, ant = [], bytearray(passo)
    for y in range(alt):
        f = bruto[y * (passo + 1)]
        lin = bytearray(bruto[y * (passo + 1) + 1 : (y + 1) * (passo + 1)])
        for i in range(passo):
            a = lin[i - bpp] if i >= bpp else 0
            b = ant[i]
            c = ant[i - bpp] if i >= bpp else 0
            if f == 1:
                lin[i] = (lin[i] + a) & 255
            elif f == 2:
                lin[i] = (lin[i] + b) & 255
            elif f == 3:
                lin[i] = (lin[i] + (a + b) // 2) & 255
            elif f == 4:
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                lin[i] = (lin[i] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        linhas.append(lin)
        ant = lin
    return larg, alt, bpp, linhas


larg, alt, bpp, linhas = ler_png(sys.argv[1])
for par in sys.argv[2:]:
    x, y = map(int, par.split(","))
    px = linhas[y][x * bpp : x * bpp + 3]
    print(f"{par}: #{px[0]:02x}{px[1]:02x}{px[2]:02x}")

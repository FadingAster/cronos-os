"""Converte para sRGB as cores baseColor que o balsam do Qt 6.4.2 grava em valores lineares.

O glTF guarda baseColorFactor em espaço linear. O PrincipledMaterial.baseColor do Qt Quick 3D
espera sRGB e o lineariza. O balsam 6.4.2 copia o fator linear direto para o hex, e a cor
escurece (ensaio de cor do OS-HMI-Q3D-01). A transparência (alfa) é linear nos dois e fica igual.

Uso: python3 -I corrigir_cor.py <componente.qml>   (altera o arquivo e lista as trocas)
"""
import re
import sys


def linear_para_srgb(c):
    s = 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055
    return max(0, min(255, round(s * 255)))


def trocar(m):
    a, r, g, b = (int(m.group(i), 16) for i in range(2, 6))
    novo = "#%02x%02x%02x%02x" % (a, *(linear_para_srgb(v / 255) for v in (r, g, b)))
    return f'{m.group(1)}"{novo}"'


caminho = sys.argv[1]
texto = open(caminho, encoding="utf-8").read()
padrao = re.compile(r'(baseColor: )"#([0-9a-fA-F]{2})([0-9a-fA-F]{2})([0-9a-fA-F]{2})([0-9a-fA-F]{2})"')
novo, n = padrao.subn(trocar, texto)
open(caminho, "w", encoding="utf-8").write(novo)
print(f"baseColor convertidas de linear para sRGB: {n}")

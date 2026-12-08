"""Gera a v5 (modelar.py) na cena aberta, sem reiniciar o Blender (OS-HMI-3D-14).

modelar.build() chama read_factory_settings, o que derruba a ponte do MCP. Este carregador lê o
código de modelar.py, troca só essa chamada por `pass` em memória e monta o carro numa coleção
nova, 'v5 revisão'. O arquivo modelar.py não é alterado por este script.

Uso no Blender: exec deste arquivo e depois gerar(detail=126).
"""

from pathlib import Path

import bpy

SOURCE = Path(r'c:\Users\Lenovo\Downloads\Cronos-Project\projects\os\hmi\assets\cronos-2024\modelar.py')
NAME = 'v5 revisão'


def limpar():
    col = bpy.data.collections.get(NAME)
    if col:
        for ob in list(col.all_objects):
            bpy.data.objects.remove(ob, do_unlink=True)
        bpy.data.collections.remove(col)
    for block in (bpy.data.meshes, bpy.data.materials, bpy.data.curves):
        for item in list(block):
            if item.users == 0:
                block.remove(item)


def gerar(detail=126, trocas=()):
    """trocas: pares (antigo, novo) aplicados só em memória, para testes isolados."""
    limpar()
    code = SOURCE.read_text(encoding='utf-8')
    reset = 'bpy.ops.wm.read_factory_settings(use_empty=True)'
    assert code.count(reset) == 1
    code = code.replace(reset, 'pass')
    for old, new in trocas:
        assert code.count(old) == 1, old
        code = code.replace(old, new)
    ns = {'__name__': 'modelar_ao_vivo', '__file__': str(SOURCE)}
    exec(compile(code, str(SOURCE), 'exec'), ns)
    ns['build'](detail)
    ns['collection'].name = NAME
    return ns

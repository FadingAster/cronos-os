#!/usr/bin/env bash
# Converte o GLB do mestre em componente QML com o balsam do Qt e expõe os
# nós das rodas como propriedades.
# Uso: gerar.sh <arquivo.glb> <pasta-de-saida> [--corrigir-cor]
# --corrigir-cor converte baseColor de linear para sRGB. Necessário com o balsam do
# Qt 6.4.2 (ensaio de cor do OS-HMI-Q3D-01). Em outra versão do Qt, medir antes de usar.
set -euo pipefail
glb=$1
saida=$2
corrigir=${3:-}
aqui=$(cd "$(dirname "$0")" && pwd)
# Só apaga uma pasta vazia ou gerada por este script (que contém balsam.log).
[ ! -e "$saida" ] || [ -f "$saida/balsam.log" ] || [ -z "$(ls -A "$saida")" ] || { echo "recuso apagar $saida: não foi gerada por gerar.sh" >&2; exit 1; }
rm -rf "$saida"
mkdir -p "$saida"
# BALSAM_OPCOES: opções extras do balsam, para diagnóstico.
/usr/lib/qt6/bin/balsam ${BALSAM_OPCOES:-} -o "$saida" "$glb" > "$saida/balsam.log" 2>&1
qml=$(ls "$saida"/*.qml)
[ "$(echo "$qml" | wc -l)" -eq 1 ] || { echo "esperava um QML em $saida" >&2; exit 1; }

# Os ids gerados vêm dos nomes do Blender sem acentos. Conferir antes de expor.
for id in roda_Dianteira_D roda_Dianteira_E roda_Traseira_D roda_Traseira_E cronos_2024; do
    grep -q "id: $id\$" "$qml" || { echo "id $id ausente em $qml" >&2; exit 1; }
done

# A linha 4 é o "Node {" da raiz. As propriedades vão logo depois dela.
[ "$(sed -n '4p' "$qml")" = "Node {" ] || { echo "raiz inesperada em $qml" >&2; exit 1; }
sed -i '4a\
    property alias carroceria: cronos_2024\
    property alias rodaDianteiraD: roda_Dianteira_D\
    property alias rodaDianteiraE: roda_Dianteira_E\
    property alias rodaTraseiraD: roda_Traseira_D\
    property alias rodaTraseiraE: roda_Traseira_E' "$qml"

if [ "$corrigir" = "--corrigir-cor" ]; then
    python3 -I "$aqui/corrigir_cor.py" "$qml"
elif [ -n "$corrigir" ]; then
    echo "opção desconhecida: $corrigir" >&2; exit 2
fi

echo "componente: $qml"
echo "malhas: $(ls "$saida"/meshes | wc -l), tamanho: $(du -sh "$saida" | cut -f1)"
echo "Model: $(grep -c 'Model {' "$qml"), PrincipledMaterial: $(grep -c 'PrincipledMaterial {' "$qml")"
echo "usos de _material: $(grep -cE '^\s*_material$' "$qml" || true)"

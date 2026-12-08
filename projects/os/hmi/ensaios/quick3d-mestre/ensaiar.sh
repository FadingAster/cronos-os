#!/usr/bin/env bash
# Ensaio completo do OS-HMI-Q3D-01 no Linux (testado no Ubuntu 24.04 do WSL 2 com Qt 6.4.2):
# gera o componente QML a partir do GLB, compila o programa e roda as duas cenas.
# Uso: ensaiar.sh <arquivo.glb> <pasta-de-trabalho> [--corrigir-cor]
set -euo pipefail
aqui=$(cd "$(dirname "$0")" && pwd)
glb=$(realpath "$1")
trab=$2
cor=${3:-}
mkdir -p "$trab/ensaio"
sha256sum "$glb"
cp "$aqui/cena.qml" "$aqui/cor.qml" "$trab/ensaio/"
bash "$aqui/gerar.sh" "$glb" "$trab/ensaio/gerado" $cor
cmake -S "$aqui" -B "$trab/build" -DCMAKE_BUILD_TYPE=Release > "$trab/cmake.log"
cmake --build "$trab/build" -j4 > "$trab/build.log"

# No WSLg, sem GALLIUM_DRIVER=d3d12 o Mesa cai no llvmpipe, que desenha na CPU.
export GALLIUM_DRIVER=${GALLIUM_DRIVER:-d3d12}
export QT_QPA_PLATFORM=${QT_QPA_PLATFORM:-wayland}
export QSG_INFO=1
for cena in cena cor; do
    rm -rf "$trab/saida-$cena"
    mkdir -p "$trab/saida-$cena"
    "$trab/build/cronos-q3d" "$trab/ensaio/$cena.qml" "$trab/saida-$cena" > /dev/null 2> "$trab/saida-$cena/qt.log"
done
grep RENDERER "$trab/saida-cena/qt.log"
cat "$trab/saida-cena/medicoes.json"
echo "ensaio de cor com tonemap linear (2D, 3D como gerado, 3D convertido para sRGB):"
python3 -I "$aqui/amostrar_png.py" "$trab/saida-cor/cor-tonemap-linear.png" 220,360 650,360 1070,360

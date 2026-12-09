#!/usr/bin/env bash
# Compila o Core e a HMI e roda todos os testes num barramento de sessão isolado:
# marco 0.1 (uptime), OS-001 a OS-005 (portas do veículo virtual), OS-006 (painel de
# desenvolvimento) e OS-007 (vidros e porta-malas).
# Uso: testar-0.1.sh [pasta-de-compilação]   (padrão: ~/cronos-0.1)
set -euo pipefail
aqui=$(cd "$(dirname "$0")" && pwd)
trab=${1:-$HOME/cronos-0.1}

export CARGO_TARGET_DIR="$trab/core"
(cd "$aqui/core" && cargo test --locked -q && cargo build --locked --release -q)

cmake -S "$aqui/hmi/app" -B "$trab/hmi" -DCMAKE_BUILD_TYPE=Release > /dev/null
cmake --build "$trab/hmi" -j"$(nproc)" > /dev/null

for teste in tst_coreclient tst_portasclient tst_carroceriaclient tst_simuladorclient; do
    CRONOS_CORE_BIN="$trab/core/release/cronos-core" dbus-run-session -- "$trab/hmi/$teste"
done

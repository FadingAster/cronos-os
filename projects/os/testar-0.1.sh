#!/usr/bin/env bash
# Marco 0.1: compila o Core e a HMI e roda os testes num barramento de sessão isolado.
# Uso: testar-0.1.sh [pasta-de-compilação]   (padrão: ~/cronos-0.1)
set -euo pipefail
aqui=$(cd "$(dirname "$0")" && pwd)
trab=${1:-$HOME/cronos-0.1}

export CARGO_TARGET_DIR="$trab/core"
(cd "$aqui/core" && cargo test --locked -q && cargo build --locked --release -q)

cmake -S "$aqui/hmi/app" -B "$trab/hmi" -DCMAKE_BUILD_TYPE=Release > /dev/null
cmake --build "$trab/hmi" -j"$(nproc)" > /dev/null

CRONOS_CORE_BIN="$trab/core/release/cronos-core" dbus-run-session -- "$trab/hmi/tst_coreclient"

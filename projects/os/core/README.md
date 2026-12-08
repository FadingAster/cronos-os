# Cronos Core

## Serviço D-Bus do marco 0.1

**OS-CORE-02 · 08/12/2026 · `cronos-core` 0.1.0.** Atributos:

- Evidência **CONFIRMADO** no Ubuntu 24.04 do WSL2, num barramento de sessão isolado (`dbus-run-session`, D-Bus 1.14.10).
- Trabalho **EM TESTE**: falta executar no AGL.
- Escopo **APROVADO**, como parte do marco 0.1.

O executável de leitura única virou um serviço permanente. A leitura de `/proc/uptime` e suas validações não mudaram. A saída JSON do OS-CORE-01 deu lugar à interface abaixo.

| Item | Valor |
|---|---|
| Nome no barramento | `org.cronos.Core` (provisório, revisar antes do empacotamento) |
| Objeto | `/org/cronos/Core/System` |
| Interface | `org.cronos.System1` (o 1 é a versão da interface) |
| Método | `ReadUptime() → (s id, s status, d value, s unit, s source, x observed_at_unix_ms)` |

- **Campos da resposta:** são os do [contrato de leitura](../README.md#contrato-de-leitura-do-protótipo).
  - `status` é `available` ou `unavailable`.
  - `value` só vale com `available`. Com `unavailable`, `value` e `observed_at_unix_ms` vêm em 0.
- **Uso:** `cronos-core [fonte]`. A fonte padrão é `/proc/uptime`; outro arquivo serve para testar a fonte indisponível. O serviço usa o barramento de sessão. O barramento e as permissões de produção ficam para o empacotamento.
- **Dependências:**
  - zbus 4.0.1, licença MIT, exige Rust 1.75 ou mais novo.
  - O cargo 1.75 do Ubuntu não escolhe versões pela versão mínima do Rust. Por isso, 10 dependências estão travadas em versões anteriores no `Cargo.lock`. Não rodar `cargo update` sem recompilar com o Rust 1.75.
  - As 95 crates usadas no Linux têm licenças MIT, Apache-2.0, BSD-2-Clause, Unlicense ou Unicode-3.0.
- **Resultados:**
  - `cargo test`: 2 testes da leitura passam. O conteúdo válido é lido, e conteúdo vazio, texto, negativo, NaN e infinito são recusados.
  - `dbus-send`: o serviço respondeu 45.772,8 s, com `/proc/uptime` em 45.772,81 s logo depois.
  - Com uma fonte inexistente, a resposta veio `unavailable`.
  - Uma segunda instância sai com `NameTaken` e código 1.
  - Os testes com a HMI estão em [OS-HMI-01](../hmi/app/README.md).
- **Arquivos:**
  - executável release de 16,4 MB, sem strip;
  - SHA-256 de `src/main.rs`: `c3ea890a…`;
  - SHA-256 de `Cargo.lock`: `678f8485…`.
- **Limitações:**
  - Não rodou no AGL.
  - A HMI consulta o valor a cada 1 s, sem sinais D-Bus.
  - Não há política de barramento definida.

**Reproduzir.** Rodar [`../testar-0.1.sh`](../testar-0.1.sh) no WSL. O script compila o Core e a HMI fora do repositório e roda todos os testes.

## Primeira execução no AGL

**OS-CORE-01 · 05/12/2026 · `cronos-core` 0.1.0.** Evidência **CONFIRMADO**, trabalho **VALIDADO** para a execução em VM e decisão de escopo **SUGERIDO** para essa leitura no protótipo. Ambiente de compilação Ubuntu 24.04 no WSL2. Ambiente de execução AGL Vimba 22.0.1, `qemux86-64`, kernel `6.18.52-yocto-standard`, QEMU com a imagem em snapshot, disco auxiliar somente leitura e rede desativada.

- A compilação dinâmica do Ubuntu falhou na VM com saída 127. `readelf -Wl` mostrou que o binário pede `/lib64/ld-linux-x86-64.so.2`. O AGL testado não tem esse caminho e fornece o carregador em `/lib/ld-linux-x86-64.so.2`. SHA-256 do binário dinâmico `6d9014707fe26d7a3f17ab5b7f0f455dfde5a8e58a0840d8b9340af66b66c36d`.
- Para reproduzir a compilação estática, executar `RUSTFLAGS='-C target-feature=+crt-static' cargo build --release --offline --locked --target x86_64-unknown-linux-gnu` no diretório do Core. Conferir a ausência do segmento `INTERP` com `readelf -Wl` e copiar o executável para um disco ext4 auxiliar. Iniciar a demo com o disco principal em snapshot e o auxiliar somente leitura. Pelo console serial, montar o auxiliar com `-o ro,noload`, executar o binário entre duas leituras de `/proc/uptime` e verificar o JSON e o SHA-256.
- A VM retornou `system.uptime` com `status=available`, valor `14,89 s` e fonte `/proc/uptime`. As leituras diretas imediatamente antes e depois foram `14,89 s` e `14,90 s`. O hash do executável na VM correspondeu ao da compilação estática temporária, `6bba2030ce6f39678ee960088b15a887f0f2d66fb9740be8c516138ea1f86a84`. O teste encerrou com código 0. SHA-256 do código-fonte `b3fbcef106155d9ab968563daa4a94a42b59da4f77ddf73836f5d7a39092bdb7`. [Código do Core](src/main.rs) · [Imagem de referência](../../../tools/agl-demo/README.md)

O teste cobre a leitura local pelo console. A próxima verificação depende de expor essa leitura à tela Flutter e empacotar o serviço para o AGL pelo Yocto. A arquitetura e os drivers da central física seguem em aberto.

#### 3.4.3. Cronos Core — serviços Rust

Decisão de linguagem: Rust para os serviços próprios de produção. Preservar bibliotecas maduras em C/C++ e utilizar Python para engenharia reversa, automação e protótipos quando apropriado. Rust oferece garantias de segurança de memória e concorrência no código seguro, mas não garante menor latência, consumo ou segurança funcional; FFI, `unsafe`, hardware e lógica continuam exigindo validação.

Responsabilidades: acesso CAN, aquisição e normalização de sinais, telemetria, diagnóstico, armazenamento, APIs, integração com serviços do sistema, energia e gerenciamento de falhas. Não reimplementar BlueZ, PipeWire ou outros serviços maduros sem justificativa.

Separar processos onde a disponibilidade for importante. Utilizar IPC para serviços (gRPC, D-Bus ou sockets Unix, conforme necessidade) e FFI/Flutter Rust Bridge para bibliotecas locais quando fizer sentido. FFI não fornece isolamento contra falhas nativas; chamadas bloqueantes não devem travar a HMI. O mecanismo de comunicação definitivo será decidido por serviço, após protótipo.

#### 3.4.5. Dados automotivos e serviços reutilizáveis

Eclipse KUKSA Databroker (Rust) e COVESA VSS são candidatos à normalização e distribuição de dados automotivos. Investigar KUKSA CAN Provider como referência inicial de integração DBC, evitando reescrita prematura. Avaliar versão, APIs, gRPC, licença, autenticação e necessidade real. KUKSA não conhece automaticamente mensagens do Fiat e não substitui a engenharia reversa.

```text
Veículo / simulador
  -> Cronos CAN Provider (captura + decodificação validada)
  -> KUKSA Databroker / VSS (candidato)
  -> Cronos Core / APIs autorizadas
  -> Cronos HMI + Cronos Mobile
```

O fluxo acima é conceitual e inicialmente somente de leitura; comandos, se futuramente autorizados, terão caminho separado, validação e permissões. O aplicativo móvel não deve ter acesso direto à rede CAN ou ao broker exposto na internet. Sinais desconhecidos, inválidos ou obsoletos não devem ser apresentados como medições válidas.

Investigar serviços Linux/AGL existentes: BlueZ (Bluetooth), PipeWire/WirePlumber e ALSA (áudio), systemd (serviços, se disponível), SQLite (dados locais), Wayland (gráficos), SocketCAN (CAN), D-Bus (IPC). Candidatos Rust: `tokio`, `socketcan`, `can-dbc`, `tonic`, `prost`, `zbus`, `serde`, `rusqlite`, `tracing`, `flutter_rust_bridge`. Não instalar todas as dependências antecipadamente; verificar manutenção, licença, versão, plataforma e necessidade. `embedded-hal` só se houver necessidade de abstração de hardware de baixo nível, não como requisito geral do Linux.

# Cronos Core

## Estrutura do código (09/12/2026)

Um único executável, `cronos-core`, dividido em pastas por responsabilidade, como propõe a [arquitetura](../../../docs/ARCHITECTURE.md#organização-interna-proposta-criar-somente-conforme-necessidade). Só existem as pastas que já têm código. Os demais módulos da proposta (clima, áudio, conectividade etc.) entram quando houver um caso concreto.

| Arquivo | Papel |
|---|---|
| `src/main.rs` | Inicialização: argumentos, conexão D-Bus e registro dos objetos |
| `src/system.rs` | Domínio sistema: leitura de `/proc/uptime` |
| `src/vehicle.rs` | Domínio veículo: portas, travas, vidros, porta-malas e a regra comum dos comandos |
| `src/adapters/virtual_vehicle.rs` | Veículo virtual: estado em memória, determinístico, sem acesso físico |
| `src/ipc/` | Fronteira D-Bus: nomes no barramento, `System1`, `Doors1`, `Body1` e `Simulator1` |

**Uso:** `cronos-core [--veiculo-virtual] [fonte-do-uptime]`. Sem `--veiculo-virtual`, o Core não oferece nenhum estado ou comando de veículo. **Testes:** [`../testar-0.1.sh`](../testar-0.1.sh) roda os testes do Core e os da HMI.

## Portas e travas do veículo virtual

**OS-002 a OS-004 · 09/12/2026 · `cronos-core` 0.1.0.** Atributos:

- Evidência **CONFIRMADO** no Ubuntu 24.04 do WSL2, num barramento de sessão isolado.
- Trabalho **EM TESTE**: falta a revisão do proprietário, e o código não rodou no AGL.
- Escopo **APROVADO**: é a primeira tarefa autorizada do [roadmap](../../../docs/ROADMAP.md#primeira-tarefa-autorizada--os-001-a-os-005-door-system-veículo-virtual).

**Contrato.** Os nomes são provisórios, como os do 0.1. O sufixo 1 é a versão da interface.

| Objeto e interface | Membro | Assinatura |
|---|---|---|
| `/org/cronos/Core/Doors` · `org.cronos.Doors1` | `ReadDoors()` | `→ a(s id, s status, s open, s lock, s source, x observed_at_unix_ms)` |
| | `Lock()` e `Unlock()` | `→ (s result, s reason)` |
| | sinal `Changed` | `a(sssssx)`, no mesmo formato de `ReadDoors` |
| `/org/cronos/Core/Simulator` · `org.cronos.Simulator1` | `SetDoorOpen(s door, b open)`, `SetAvailable(b available)`, `SetSafeCondition(b confirmed)`, `SetSpeed(d kmh)`, `SetDriverOnlyUnlock(b enabled)`, `PressKeyLock()`, `PressKeyUnlock()` | sem retorno; porta desconhecida ou velocidade negativa ou não finita → `InvalidArgs` |
| | `ReadState()` (OS-006) | `→ (a(s id, s open, s lock) doors, b available, b safe_condition, d speed_kmh, b driver_only_unlock)`. Ampliado no OS-007 com mais três argumentos no fim; ver [vidros e porta-malas](#vidros-e-porta-malas-do-veículo-virtual) |

- **Portas:** `door.front_left`, `door.front_right`, `door.rear_left` e `door.rear_right`, sempre nesta ordem.
- **Campos:**
  - `status` é `available` ou `unavailable`;
  - `open` é `open`, `closed` ou `unknown`;
  - `lock` é `locked`, `unlocked` ou `unknown`, separado da abertura;
  - `source` é `simulator`.

  Com `unavailable`, `open` e `lock` vêm `unknown` e o instante vem 0.
- **Comandos:**
  - São explícitos, sem alternância. O Core responde depois de executar: `("confirmed", "")` ou `("rejected", motivo)`.
  - Motivos: `unavailable` (fonte indisponível) e `unsafe_condition` (condição segura simulada não confirmada).
  - O comando vale para as quatro portas. A trava é informada por porta, porque a granularidade física do travamento do Cronos é **DESCONHECIDA**.
- **Notificação:** `Changed` sai só quando o estado observado muda (abertura, trava ou disponibilidade). Comando rejeitado não emite sinal.
- **Veículo virtual:**
  - O estado inicial é fixo: fonte disponível, condição segura confirmada, carro parado, portas fechadas e travadas, destravamento só do motorista desligado.
  - Desde 09/12/2026, o veículo virtual segue o manual e o relato do proprietário ([VEH-MAN-01 e VEH-OBS-01](../../../docs/VEHICLE.md#211-comportamento-documentado-no-manual-oficial-linha-2024)):
    - **Travamento automático:** quando a velocidade passa de abaixo de 20 km/h para 20 km/h ou mais, com as quatro portas fechadas, todas travam. Acontece uma vez por passagem: quem destravar com o carro andando só vê nova trava depois que a velocidade cair e subir de novo.
    - **Botões da chave:**
      - Travar trava as quatro, mesmo com porta aberta.
      - Destravar abre as quatro. Com `SetDriverOnlyUnlock(true)`, o primeiro toque abre só a dianteira esquerda (motorista) e o seguinte abre as quatro. Não há janela de tempo entre os toques (comentário `shortcut` no código).
      - A chave é ação física: não passa pela regra dos comandos e funciona mesmo com a fonte de leitura indisponível.
    - **`Lock` e `Unlock` do Cronos OS** equivalem ao botão central do painel: sempre as quatro portas, sem depender da opção da chave.
  - Com a fonte indisponível, a leitura vem desconhecida. Quando a fonte volta, a leitura mostra de novo o estado guardado.
  - `Simulator1` só existe com `--veiculo-virtual`. Ele serve aos testes e ao [painel de desenvolvimento](../hmi/app/README.md#os-hmi-03--09122026--painel-de-desenvolvimento-os-006) (OS-006).
  - `ReadState` devolve o estado real do veículo virtual, inclusive o que a fonte indisponível esconde do `ReadDoors`. As portas vêm na ordem do contrato. Velocidade e opções não emitem `Changed`; quem as muda relê.

**Resultados.**

- **`cargo test`:** 14 testes passam:
  - 2 do uptime, que só mudaram de arquivo;
  - 2 do domínio: identificadores e regra dos comandos;
  - 10 do veículo virtual: estado inicial, portas independentes, travar e destravar, fonte indisponível, condição insegura, travamento a 20 km/h, porta aberta impedindo o travamento automático, chave no padrão, chave só do motorista e chave com a fonte indisponível.
- **`dbus-send`** no barramento isolado:
  - sem a opção, `ReadDoors` respondeu `org.freedesktop.DBus.Error.UnknownObject` e `ReadUptime` continuou disponível;
  - com a opção, saíram a leitura inicial, `SetDoorOpen` aceito, `door.trunk` recusado com `InvalidArgs`, `Unlock` confirmado, `Lock` rejeitado com `unsafe_condition` e depois com `unavailable`, e a leitura indisponível com `unknown` e instante 0;
  - o `dbus-monitor` registrou 3 sinais `Changed`, um por mudança observada;
  - em 09/12, depois de `SetAvailable(false)`, `ReadState` respondeu as quatro portas `closed` e `locked`, `available` falso, `safe_condition` verdadeiro, velocidade 0 e opção desligada.
- **Uptime:** a divisão em módulos não mudou o contrato de `ReadUptime`. Os 7 testes do OS-HMI-01 passaram de novo.
- **Testes com a HMI:** estão em [OS-HMI-02](../hmi/app/README.md#os-hmi-02--09122026--portas-do-veículo-virtual).
- **Compilação:** release sem warnings; executável de 16,6 MB, sem strip.

**Limitações.**

- Um comando que expira na HMI ainda pode ser executado depois, se o Core estava travado e voltar. O teste `prazoEsgotadoSemSucessoFalso` mostra esse caso. A HMI não informa sucesso, e o estado aparece pela leitura. Antes de qualquer atuação real, vale avaliar um prazo de validade no próprio comando.
- O IPC usa o veículo virtual diretamente (comentário `shortcut` em `ipc/doors.rs`; desde o OS-007, em `ipc/mod.rs`). Um trait de adaptador entra com o primeiro adaptador real.
- **Ordem das chamadas não garantida.** O zbus 4.0.1 despacha cada chamada recebida numa tarefa própria (`src/connection/mod.rs` do crate, linhas 1013 a 1019). Duas chamadas seguidas do mesmo cliente podem, em tese, ser executadas fora de ordem. Isso foi achado na leitura do código, em 09/12/2026, e nunca apareceu nos testes. Os clientes de hoje evitam o caso: a HMI manda um comando por vez, e o painel de desenvolvimento põe as alterações em fila. Antes de comandos reais, decidir se a ordem deve ser garantida no Core.
- Política do barramento, permissões e autorização dos comandos continuam pendentes, como no 0.1.

**Arquivos (SHA-256).** Versão do OS-006, mantida como histórico. A versão atual está em [vidros e porta-malas](#vidros-e-porta-malas-do-veículo-virtual). Antes do OS-006, `virtual_vehicle.rs` era `9e5e4d1e…` e `simulator.rs` era `d88767b9…`.

| Arquivo | Hash |
|---|---|
| `src/main.rs` | `9fd44846…` |
| `src/system.rs` | `f37a0cc8…` |
| `src/vehicle.rs` | `68b64b7d…` |
| `src/adapters/virtual_vehicle.rs` | `22e7e7ca…` |
| `src/ipc/mod.rs` | `375a14ae…` |
| `src/ipc/system.rs` | `11883dca…` |
| `src/ipc/doors.rs` | `affb7e38…` |
| `src/ipc/simulator.rs` | `0be16fa5…` |

## Vidros e porta-malas do veículo virtual

**OS-007 · 09/12/2026 · `cronos-core` 0.1.0.** Atributos:

- Evidência **CONFIRMADO** no Ubuntu 24.04 do WSL2, num barramento de sessão isolado.
- Trabalho **EM TESTE**: falta a revisão do proprietário, e o código não rodou no AGL.
- Escopo **APROVADO**: o proprietário mandou seguir com o OS-007 e decidiu os pontos de posição do vidro, comando pela tela e porta-malas ([DECISIONS](../../../docs/DECISIONS.md#decisões-de-09122026-vidros-e-porta-malas-os-007)).

**Contrato.** Mesmas convenções das portas.

| Objeto e interface | Membro | Assinatura |
|---|---|---|
| `/org/cronos/Core/Body` · `org.cronos.Body1` | `ReadBody()` | `→ a(s id, s status, s open, s source, x observed_at_unix_ms)` |
| | `Open(s id)` e `Close(s id)` | `→ (s result, s reason)`; id fora do contrato → `InvalidArgs` |
| | sinal `Changed` | `a(ssssx)`, no mesmo formato de `ReadBody` |
| `/org/cronos/Core/Simulator` · `org.cronos.Simulator1` | `SetBodyOpen(s id, b open)`, `SetIgnition(b on)`, `SetWindowPositionAvailable(b available)`, `SetWindowObstacle(s window, b present)` | sem retorno; id desconhecido, ou porta-malas em `SetWindowObstacle` → `InvalidArgs` |
| | `ReadState()` | os cinco argumentos do OS-006 e mais `a(s id, s open, b obstacle) parts, b ignition_on, b window_position_available`. Assinatura completa: `a(sss)bbdba(ssb)bb` |

- **Peças:** `window.front_left`, `window.front_right`, `window.rear_left`, `window.rear_right` e `trunk`, sempre nesta ordem.
- **Campos:** `status` é `available` ou `unavailable`; `open` é `open`, `closed` ou `unknown`. Vidro `open` é qualquer posição que não seja fechado. Com `unavailable`, `open` vem `unknown` e o instante vem 0.
- **Duas causas de `unavailable`:**
  - a fonte de leitura do veículo (`SetAvailable(false)`), que agora vale também para vidros e porta-malas;
  - só nos vidros, o carro não informar a posição (`SetWindowPositionAvailable(false)`). Se o Cronos tem esse sinal é **DESCONHECIDO** ([VEH-OBS-02](../../../docs/VEHICLE.md#232-vidros-relato-de-09122026)).
- **Resultados dos comandos:**
  - `("confirmed", "")`: executado, e a leitura mostra o resultado;
  - `("sent", "")`: só nos vidros sem posição informada. O pedido foi aceito, mas o Core não sabe se o vidro chegou ao fim. **Não é sucesso confirmado**;
  - `("rejected", motivo)`: os motivos das portas (`unavailable`, `unsafe_condition`) e mais `ignition_off`, `vehicle_moving`, `pinch_protection` e `not_supported`.
- **Vidros:**
  - abrem ou fecham até o fim, como o toque único do manual;
  - só com a chave em MAR, senão `ignition_off` (manual, pp. B-52 e B-53);
  - **antiesmagamento:** fechando contra um obstáculo, o vidro para e volta, e continua aberto. Com a posição informada, a resposta é `pinch_protection`. Sem ela, é `sent`, porque o Core não teria como saber;
  - o comando não depende da posição informada. Assim a tela mostra os mesmos botões com ou sem posição.
- **Porta-malas:**
  - `Open` solta a fechadura, como o pedido ao BCM decidido pelo proprietário;
  - recusado com `vehicle_moving` com qualquer velocidade acima de 0. O manual diz que a trava se desativa com o carro em movimento; o limiar real é **DESCONHECIDO**;
  - `Close` é `not_supported`: a tampa fecha à mão.
- **Notificação:** `Changed` do `Body1` sai só quando o estado observado dos vidros ou do porta-malas muda. A mesma alteração pode emitir os dois sinais. Exemplo: `SetAvailable` muda portas, vidros e porta-malas.
- **Veículo virtual:** estado inicial fixo, com chave em MAR, vidros e porta-malas fechados, posição informada e sem obstáculos. `SetBodyOpen` imita o botão físico do vidro ou a mão na tampa: muda o estado direto, sem as regras do comando, como `SetDoorOpen`.

**Resultados.**

- **`cargo test`:** 21 testes passam, 7 deles novos:
  - estado inicial;
  - abrir e fechar o vidro;
  - chave fora de MAR;
  - posição não informada com `sent`;
  - antiesmagamento com e sem posição;
  - porta-malas só abre e só parado;
  - regra comum nos vidros e no porta-malas.

  O teste dos identificadores passou a cobrir as peças.
- **`dbus-send`** no barramento isolado:
  - leitura inicial com as cinco peças `available` e `closed`;
  - `Open(window.rear_left)` → `confirmed`;
  - `Close(trunk)` → `rejected`/`not_supported`;
  - `Open(door.front_left)` → `InvalidArgs`;
  - sem posição informada, `Close(window.rear_left)` → `sent`, e a leitura saiu com os quatro vidros `unavailable`/`unknown` e o porta-malas `available`;
  - `SetWindowObstacle(trunk)` → `InvalidArgs`;
  - chave em STOP, `Open(window.front_left)` → `rejected`/`ignition_off`;
  - a 5 km/h, `Open(trunk)` → `rejected`/`vehicle_moving`;
  - `ReadState` respondeu na assinatura `a(sss)bbdba(ssb)bb`.
- **Testes com a HMI:** estão em [OS-HMI-04](../hmi/app/README.md#os-hmi-04--09122026--vidros-e-porta-malas-os-007).
- **Compilação:** release, testes do Core e HMI sem warnings.

**Mudanças nos arquivos existentes.** `apply` e o tipo `Shared` passaram de `ipc/doors.rs` para `ipc/mod.rs`, e `apply` agora emite o `Changed` das duas interfaces. `Lock` e `Unlock` recebem a conexão em vez do contexto do sinal. O contrato do `Doors1` não mudou: os 14 testes do `tst_portasclient` passaram sem alteração.

**Limitações.**

- Os vidros se movem na hora. No carro, levam alguns segundos, e a resposta só poderia confirmar depois da leitura. Fica para quando o tempo real for medido.
- Sem o minuto de vidros depois do STOP nem o fim desse tempo ao abrir uma porta dianteira (manual, pp. B-52 e B-53). O veículo virtual não tem relógio (comentário `shortcut` no código).
- Sem o bloqueio dos vidros traseiros pelo motorista. Ele age nos botões das portas traseiras, que o painel não simula.
- `SetIgnition` não muda mais nada: velocidade e portas continuam livres com a chave em STOP.
- Antes de comandos reais, ainda falta verificar se o antiesmagamento do carro age quando o pedido vem pela rede, e não pelo botão físico.

**Arquivos (SHA-256).** Versão do OS-007.

| Arquivo | Hash |
|---|---|
| `src/main.rs` | `6092b43f…` |
| `src/system.rs` | `f37a0cc8…` |
| `src/vehicle.rs` | `cd39754b…` |
| `src/adapters/virtual_vehicle.rs` | `f26a7eaf…` |
| `src/ipc/mod.rs` | `593681c3…` |
| `src/ipc/system.rs` | `11883dca…` |
| `src/ipc/doors.rs` | `c736fcb4…` |
| `src/ipc/body.rs` | `50c42c80…` |
| `src/ipc/simulator.rs` | `0cd5c13d…` |

## Serviço D-Bus do marco 0.1

O código desta seção ficava todo em `src/main.rs` (SHA-256 `c3ea890a…`). Em 09/12/2026 ele foi dividido entre `system.rs` e `ipc/system.rs`, sem mudar o contrato.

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

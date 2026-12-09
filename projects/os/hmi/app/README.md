# Cronos HMI: aplicação Qt

Esta é a janela de testes do Cronos OS. **Não é a Home aprovada** em [DESIGN.md](../DESIGN.md). Ela tem dois painéis, os dois com dados do [Cronos Core](../../core/README.md) lidos por D-Bus:

- o tempo de atividade do sistema (marco 0.1);
- as portas e travas do veículo virtual (OS-005).

## Estrutura

| Pasta ou arquivo | Papel |
|---|---|
| `main.cpp` | Cria os clientes e os registra no QML como `Core` e `Portas` |
| `ipc/` | Fronteira com o Core: clientes Qt D-Bus em C++ mínimo. `coreclient` lê o uptime; `portasclient` cuida das portas e dos comandos |
| `qml/` | `Main.qml` (janela), `PainelUptime.qml` e `PainelPortas.qml` |
| `testes/` | QtTest contra o `cronos-core` real |
| `capturas/` | Imagens das telas usadas como evidência |

## Executar no WSL (Ubuntu 24.04)

- **Testes:** `projects/os/testar-0.1.sh [pasta]`. O script compila o Core e a HMI fora do repositório (padrão `~/cronos-0.1`) e roda todos os testes num barramento de sessão isolado.
- **Ver a tela:** depois dos testes, rodar `dbus-run-session -- bash -c '~/cronos-0.1/core/release/cronos-core --veiculo-virtual & ~/cronos-0.1/hmi/cronos-hmi'`. Para mudar o veículo virtual com a tela aberta, usar `dbus-send` com `org.cronos.Simulator1` no mesmo barramento ([contrato](../../core/README.md#portas-e-travas-do-veículo-virtual)). No WSLg, `GALLIUM_DRIVER=d3d12` faz a tela usar a GPU ([OS-HMI-Q3D-01](../ensaios/quick3d-mestre/README.md)).

## OS-HMI-02 · 09/12/2026 · Portas do veículo virtual

Atributos:

- Evidência **CONFIRMADO** no Qt 6.4.2, CMake 3.28.3, WSL2 e barramento isolado.
- Trabalho **EM TESTE**: falta a revisão do proprietário, e o código não rodou no AGL.
- Escopo **APROVADO**: é o OS-005 do [roadmap](../../../docs/ROADMAP.md#primeira-tarefa-autorizada--os-001-a-os-005-door-system-veículo-virtual).

**Implementação.**

- `PortasClient`, em C++:
  - Chama `ReadDoors` a cada 1 s, de forma assíncrona, com prazo de 500 ms. Essa leitura também revela o Core ausente ou travado.
  - Recebe o sinal `Changed` para mudanças imediatas.
  - Estados da conexão: Aguardando, Conectado, Sem veículo (o Core respondeu `UnknownObject`, isto é, rodou sem `--veiculo-virtual`) e Sem conexão.
  - Porta ausente, indisponível ou fora do contrato aparece como desconhecida. Fora de Conectado, as quatro portas aparecem como desconhecidas, sem o último valor.
- **Comandos** `travar()` e `destravar()`:
  - Um por vez, com prazo de 2 s. Estados: Pendente, Confirmado, Rejeitado (com o motivo) e Sem confirmação (prazo esgotado, Core ausente ou resposta fora do contrato).
  - Sem conexão, o pedido é rejeitado na própria HMI e não sai.
  - O comando nunca muda o estado exibido. Depois da resposta, a HMI faz uma leitura nova. Não há repetição automática.
- **`PainelPortas.qml`:** selo SIMULAÇÃO quando a fonte é `simulator`, estado da conexão, quatro portas, botões Travar e Destravar e o resultado do comando.
  - Os botões ficam desabilitados sem conexão e com um comando pendente.
  - Os botões são `Rectangle` com `TapHandler` e papel de acessibilidade `Button`, porque o módulo QML Qt Quick Controls não está instalado no WSL. Sem 3D, animação ou acabamento visual.

**Testes.** `tst_portasclient` roda contra o `cronos-core` real, com leitura a cada 100 ms, prazo de 300 ms e prazo de comando de 800 a 1000 ms. Passaram 14 de 14 (12 casos, mais a preparação e o encerramento). As duas suítes passaram 5 de 5 vezes seguidas.

| Caso | Resultado |
|---|---|
| Estado inicial | Conectado; quatro portas na ordem do contrato, disponíveis, fechadas e travadas; fonte `simulator`; instante maior que 0 |
| Mudanças pelo sinal | Com a leitura periódica em 60 s, as aberturas de portas diferentes chegam só pelo `Changed`; `door.trunk` é recusado |
| Travar e destravar | Pendente logo após o pedido, sem antecipar a trava; um segundo pedido durante o pendente é ignorado; Confirmado e trava atualizada nos dois sentidos |
| Condição insegura | Rejeitado com `unsafe_condition`; as portas continuam travadas |
| Fonte indisponível | Portas desconhecidas com a fonte informada, conexão mantida; comando rejeitado com `unavailable`; ao voltar a fonte, o estado guardado reaparece |
| Travamento automático (09/12) | Com a leitura periódica em 60 s: velocidade negativa recusada; 15 km/h não trava; 25 km/h trava as quatro, e a tela recebe a mudança pelo `Changed` |
| Chave (09/12) | Destravar abre as quatro por padrão. Com `SetDriverOnlyUnlock(true)`, o primeiro toque abre só a dianteira esquerda e o segundo abre as quatro |
| Core ausente | Sem conexão, portas desconhecidas; comando rejeitado na HMI com `sem_conexao` |
| Core sem `--veiculo-virtual` | Sem veículo; comando rejeitado na HMI com `sem_veiculo`; `Simulator1` não existe |
| Core encerrado e reiniciado | Sem conexão, sem o estado anterior; depois Conectado com o estado do novo Core |
| Prazo esgotado | Core pausado (SIGSTOP): Sem confirmação e Sem conexão. Depois de SIGCONT o Core executa o pedido que ficou na fila: a trava aparece pela leitura, e o comando continua Sem confirmação |
| Sem repetição | Core pausado e depois encerrado: o novo Core não recebe o pedido de novo, e as portas seguem travadas |

**Capturas.** Feitas com a QPA offscreen e o renderizador software, em 1280 × 720, por um programa de rascunho que carrega o mesmo `qml/Main.qml`:

- [destravar confirmado, porta traseira esquerda aberta](capturas/portas-confirmado.png);
- [fonte indisponível e comando rejeitado](capturas/portas-indisponivel.png);
- [sem conexão](capturas/portas-sem-conexao.png).

O executável `cronos-hmi` também abriu na QPA offscreen com o Core em `--veiculo-virtual` e ficou 3 s aberto, sem mensagens do QML.

**Arquivos (SHA-256).** Os arquivos do OS-HMI-01 mudaram de pasta sem mudar de conteúdo: `ipc/coreclient.cpp`, `ipc/coreclient.h` e `testes/tst_coreclient.cpp` mantêm os hashes da tabela abaixo. O `Main.qml` do 0.1 virou `qml/PainelUptime.qml`, e o tamanho da fonte dos estados sem valor caiu de 48 para 40 px, para caber em meia janela.

| Arquivo | Hash |
|---|---|
| `main.cpp` | `28cdcc4a…` |
| `CMakeLists.txt` | `733aafe2…` |
| `ipc/portasclient.cpp` | `49f514f7…` |
| `ipc/portasclient.h` | `2422bfd4…` |
| `qml/Main.qml` | `553bfae3…` |
| `qml/PainelUptime.qml` | `e8e89dc5…` |
| `qml/PainelPortas.qml` | `166a68b9…` |
| `testes/tst_portasclient.cpp` | `4d68d3e5…` |

**Limitações.**

- Uma resposta de comando que chega depois do prazo é descartada. Se o Core executou o pedido mesmo assim, o efeito só aparece pela leitura.
- A janela mistura dois painéis de teste. A Home e a aba Veículo do DESIGN.md continuam por implementar (OS-010 a OS-012).
- Qt 6.4.2 de desktop, sem GPU nas capturas. Não rodou no AGL.

**Próximo passo.** Revisão do proprietário. Depois, OS-006: painel de desenvolvimento sobre `org.cronos.Simulator1`.

## OS-HMI-01 · 08/12/2026 · Cliente D-Bus e tela de teste

Atributos:

- Evidência **CONFIRMADO** no Qt 6.4.2, CMake 3.28.3, WSL2 e barramento isolado.
- Trabalho **EM TESTE**: falta executar no AGL.
- Escopo **APROVADO**, como parte do marco 0.1.

**Implementação.**

- `CoreClient`, em C++, chama `ReadUptime` a cada 1 s, de forma assíncrona e com prazo de 500 ms. Não envia nova consulta enquanto a anterior está pendente.
- Os estados são Aguardando, Disponível, Indisponível e Sem conexão.
  - Fora de Disponível, o valor volta a 0 e a tela mostra só o estado, sem o último valor.
  - Uma resposta fora da assinatura `ssdssx` conta como Indisponível.
- `Main.qml` usa a paleta aproximada do Orbital Violet e um rodapé que identifica a tela de teste.

**Testes.** `tst_coreclient` roda contra o `cronos-core` real, com consulta a cada 100 ms e prazo de 300 ms. Passaram 7 de 7 (5 casos, mais a preparação e o encerramento do QtTest):

| Caso | Resultado |
|---|---|
| Core ausente no início | Sem conexão |
| Leitura válida | Disponível, fonte `/proc/uptime`, valor aumenta |
| Fonte inexistente | Indisponível, valor 0, fonte informada |
| Core encerrado e reiniciado | Sem conexão com valor 0; depois Disponível |
| Core pausado (SIGSTOP) por 1,4 s | Sem conexão após o prazo; o maior intervalo entre ticks de um timer de 16 ms foi de 21 ms; volta a Disponível após SIGCONT |

**Capturas.** Feitas com a QPA offscreen e o renderizador software, em 1280 × 720, por um programa de rascunho que carrega o mesmo `Main.qml`:

- [disponível](capturas/disponivel.png);
- [dado indisponível](capturas/indisponivel.png);
- [sem conexão](capturas/sem-conexao.png).

O executável `cronos-hmi` também abriu na QPA offscreen e ficou 3 s aberto sem erros de QML.

**Arquivos (SHA-256).**

| Arquivo | Hash |
|---|---|
| `coreclient.cpp` | `091ebde3…` |
| `coreclient.h` | `d14ea6fb…` |
| `main.cpp` | `8319ba36…` |
| `Main.qml` | `454950dd…` |
| `tst_coreclient.cpp` | `4f3d795d…` |

**Limitações.**

- A responsividade foi medida por um timer dentro do teste, não pelos quadros da tela.
- Qt 6.4.2 de desktop, sem GPU nas capturas. Não rodou no AGL.
- O reinício do próprio `dbus-daemon` não foi testado.
- O formato h:mm:ss não separa dias.

**Próximo passo.** Executar o Core e a HMI numa imagem AGL com Qt na VM (passo 6 do 0.1). A demo testada em 03/12/2026 é a de Flutter. Depois, a revisão do proprietário encerra o 0.1, antes do refinamento visual.

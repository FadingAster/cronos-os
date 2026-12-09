# Cronos HMI: aplicação Qt

Esta é a janela de testes do Cronos OS. **Não é a Home aprovada** em [DESIGN.md](../DESIGN.md). Ela tem três painéis, todos com dados do [Cronos Core](../../core/README.md) lidos por D-Bus:

- o tempo de atividade do sistema (marco 0.1);
- as portas e travas do veículo virtual (OS-005);
- os vidros e o porta-malas do veículo virtual (OS-007).

Ao lado dela pode rodar o painel de desenvolvimento (OS-006), um executável separado que mexe no veículo virtual. Ele não faz parte da HMI do produto.

## Estrutura

| Pasta ou arquivo | Papel |
|---|---|
| `main.cpp` | Cria os clientes e os registra no QML como `Core`, `Portas` e `Carroceria` |
| `ipc/` | Fronteira com o Core: clientes Qt D-Bus em C++ mínimo. `coreclient` lê o uptime; `portasclient` cuida das portas e `carroceriaclient` dos vidros e do porta-malas, com os comandos |
| `qml/` | `Main.qml` (janela), `PainelUptime.qml`, `PainelPortas.qml`, `PainelCarroceria.qml` e `Botao.qml` |
| `dev/` | Painel de desenvolvimento `cronos-painel-dev`: `main.cpp`, `simuladorclient` (cliente de `Simulator1`) e `PainelDev.qml` |
| `testes/` | QtTest contra o `cronos-core` real |
| `capturas/` | Imagens das telas usadas como evidência |

## Executar no WSL (Ubuntu 24.04)

- **Testes:** `projects/os/testar-0.1.sh [pasta]`. O script compila o Core e a HMI fora do repositório (padrão `~/cronos-0.1`) e roda todos os testes num barramento de sessão isolado.
- **Ver a tela:** depois dos testes, rodar `dbus-run-session -- bash -c '~/cronos-0.1/core/release/cronos-core --veiculo-virtual & ~/cronos-0.1/hmi/cronos-painel-dev & ~/cronos-0.1/hmi/cronos-hmi'`. Abrem duas janelas no mesmo barramento: a HMI, com o que ela lê, e o painel de desenvolvimento, com o estado real e os controles do veículo virtual. `dbus-send` com `org.cronos.Simulator1` continua servindo ([portas](../../core/README.md#portas-e-travas-do-veículo-virtual), [vidros e porta-malas](../../core/README.md#vidros-e-porta-malas-do-veículo-virtual)). No WSLg, `GALLIUM_DRIVER=d3d12` faz a tela usar a GPU ([OS-HMI-Q3D-01](../ensaios/quick3d-mestre/README.md)).

## OS-HMI-04 · 09/12/2026 · Vidros e porta-malas (OS-007)

Atributos:

- Evidência **CONFIRMADO** no Qt 6.4.2, CMake 3.28.3, WSL2 e barramento isolado.
- Trabalho **EM TESTE**: falta a revisão do proprietário.
- Escopo **APROVADO**: o proprietário escolheu o OS-007 e decidiu como tratar a posição do vidro, o comando pela tela e o porta-malas ([DECISIONS](../../../docs/DECISIONS.md#decisões-de-09122026-vidros-e-porta-malas-os-007)).

**Implementação.**

- **`CarroceriaClient`, em C++:** o mesmo ciclo do `PortasClient` sobre `org.cronos.Body1`:
  - `ReadBody` a cada 1 s e o sinal `Changed`;
  - um comando por vez, sem repetição automática, sem antecipar o estado;
  - quatro estados da conexão.

  A diferença é o resultado **Enviado**, para o `sent` do Core: o pedido foi aceito, mas o carro não informa a posição do vidro. Ele nunca aparece como sucesso. O ciclo de conexão foi copiado do `PortasClient`, com comentário `shortcut`: uma base comum entra no terceiro cliente.
- **`PainelCarroceria.qml`,** na metade direita da janela de testes:
  - os quatro vidros com o estado lido e os botões **Abrir** e **Fechar**;
  - o porta-malas com o estado lido e só o botão **Abrir**. A tampa fecha à mão;
  - **os mesmos botões com ou sem posição informada,** como pediu o proprietário. Sem posição, o vidro mostra "Posição desconhecida" e a resposta aparece em âmbar, como "enviado ao carro, sem confirmação";
  - rejeições em vermelho, com o motivo: chave fora de MAR, carro em movimento, antiesmagamento, fonte indisponível, condição segura.
- **Janela de testes:** continua em 1280 × 720. O uptime e as portas dividem a metade esquerda, sem mudar os seus arquivos. O botão das telas virou `qml/Botao.qml`, com o tamanho da fonte proporcional à altura. Antes era um componente dentro do `PainelPortas.qml`, e agora serve aos dois painéis.
- **Painel de desenvolvimento:**
  - nova seção de vidros e porta-malas: abrir e fechar como o botão físico, e um interruptor de obstáculo por vidro;
  - chave em MAR ou STOP;
  - na seção de falhas, "Posição dos vidros informada";
  - relê também no sinal `Body1.Changed`;
  - janela de 680 × 760, com rolagem.

**Testes.** `tst_carroceriaclient` roda contra o `cronos-core` real, com leitura a cada 100 ms ou 60 s, prazo de 300 ms e prazo de comando de 800 a 1000 ms. Passaram 14 de 14 (12 casos, mais a preparação e o encerramento). O `tst_simuladorclient` ganhou um caso e passou a conferir as peças: 10 de 10. As quatro suítes passaram 5 de 5 vezes seguidas: 7, 14, 14 e 10. A compilação da HMI, do Core e dos testes do Core saiu sem warnings.

| Caso (`tst_carroceriaclient`) | Resultado |
|---|---|
| Estado inicial | Conectado; quatro vidros na ordem do contrato e o porta-malas, todos `available` e `closed`, fonte `simulator`, instante maior que 0 |
| Mudanças pelo sinal | Com a leitura em 60 s, o vidro traseiro esquerdo e o porta-malas abertos pelo simulador aparecem pelo `Changed`; `SetBodyOpen(door.front_left)` é recusado |
| Abrir e fechar vidro | Pendente sem antecipar o estado; o segundo pedido é ignorado; Confirmado e depois a leitura `open`; Fechar confirmado e `closed`; id fora do contrato termina em Sem confirmação |
| Porta-malas | Abrir confirmado e `open`; Fechar rejeitado (`not_supported`); fechado à mão, a 5 km/h Abrir é rejeitado (`vehicle_moving`) e continua `closed` |
| Chave fora de MAR | Abrir vidro rejeitado (`ignition_off`); nada muda |
| Posição não informada | Vidros `unavailable`/`unknown`, porta-malas segue lido, conexão segue Conectado; Abrir termina em **Enviado** e o vidro segue `unknown`; com a posição de volta, a leitura mostra o vidro aberto |
| Antiesmagamento | Com obstáculo, Fechar é rejeitado (`pinch_protection`) e o vidro continua `open`; obstáculo no porta-malas é recusado |
| Fonte indisponível | As cinco peças `unavailable`; Abrir porta-malas rejeitado (`unavailable`) |
| Core ausente | Sem conexão, tudo `unknown`; comando rejeitado na HMI (`sem_conexao`) |
| Core sem `--veiculo-virtual` | Sem veículo; comando rejeitado na HMI (`sem_veiculo`) |
| Perda de conexão e recuperação | Core encerrado: Sem conexão e nada do estado anterior; novo Core: estado inicial |
| Prazo esgotado | Com o Core pausado, Abrir termina em Sem confirmação; ao retomar, o vidro aparece aberto pela leitura e o comando continua sem confirmação |

| Caso novo ou ampliado (`tst_simuladorclient`) | Resultado |
|---|---|
| Estado inicial | Também confere as cinco peças fechadas, sem obstáculo, chave em MAR e posição informada |
| Vidros e porta-malas | Abre vidro e porta-malas, põe obstáculo, chave em STOP e posição não informada; o painel segue mostrando o vidro aberto. Obstáculo no porta-malas e `door.front_left` mostram a mensagem do Core |
| Mudança por outro cliente | `Body1.Open` feito por fora aparece no painel pelo sinal |
| Core sem `--veiculo-virtual` | Também sem peças |

**Capturas.** A tela de testes foi capturada com a QPA offscreen e o renderizador software, em 1280 × 720. O painel de desenvolvimento usou a tela do WSLg (QPA `xcb`, OpenGL do Mesa), com a altura aumentada para 1000 para caber tudo sem rolagem. As capturas foram feitas por programas de rascunho que carregam os mesmos QML.

- [vidro traseiro esquerdo aberto pelo comando, confirmado; porta-malas aberto pelo simulador](capturas/carroceria-confirmado.png);
- [posição não informada: "Posição desconhecida" nos quatro vidros e Fechar enviado sem confirmação](capturas/carroceria-sem-posicao.png);
- [antiesmagamento: Fechar rejeitado e o vidro aberto](capturas/carroceria-antiesmagamento.png);
- [a 30 km/h, Abrir porta-malas rejeitado](capturas/carroceria-em-movimento.png);
- [painel de desenvolvimento com obstáculo, chave em STOP, posição não informada e porta-malas aberto](capturas/painel-dev-vidros.png).

O `cronos-hmi` e o `cronos-painel-dev` abriram na QPA offscreen com o Core em `--veiculo-virtual` e ficaram 3 s abertos, sem mensagens do QML.

**Arquivos (SHA-256).** Antes do OS-007, o `PainelDev.qml` era `d55323a7…`, o `simuladorclient.cpp` era `385500f7…`, o `simuladorclient.h` era `77bd8e08…` e o `tst_simuladorclient.cpp` era `d4b55402…`.

| Arquivo | Hash |
|---|---|
| `CMakeLists.txt` | `577eb302…` |
| `main.cpp` | `cc9e34ec…` |
| `ipc/carroceriaclient.cpp` | `cde88bec…` |
| `ipc/carroceriaclient.h` | `bf5b158d…` |
| `qml/Main.qml` | `9697a5ea…` |
| `qml/PainelCarroceria.qml` | `93e798b6…` |
| `qml/PainelPortas.qml` | `291460b7…` |
| `qml/Botao.qml` | `1a1d8c16…` |
| `dev/simuladorclient.cpp` | `269288b8…` |
| `dev/simuladorclient.h` | `32837d9f…` |
| `dev/PainelDev.qml` | `c40bacf3…` |
| `testes/tst_carroceriaclient.cpp` | `a3e208f0…` |
| `testes/tst_simuladorclient.cpp` | `bcc4756c…` |

**Limitações.**

- No veículo virtual, os vidros se movem na hora. Com o tempo real do carro, a tela precisará de um estado intermediário entre o pedido e a leitura.
- "Posição desconhecida" aparece nos dois casos: o carro não informa a posição, ou a fonte inteira caiu. A diferença só aparece na resposta ao comando (`sent` ou `rejected`/`unavailable`).
- A tela de testes usa botões. Os gestos da Home (toque duplo fecha, toque prolongado abre) ficam para a HMI do produto ([DESIGN.md](../DESIGN.md#home--gêmeo-digital-ambiente-e-interações-decisões-de-0812)).
- Não rodou no AGL.

**Próximo passo.** Revisão do proprietário do OS-002 ao OS-007.

## OS-HMI-03 · 09/12/2026 · Painel de desenvolvimento (OS-006)

Atributos:

- Evidência **CONFIRMADO** no Qt 6.4.2, CMake 3.28.3, WSL2 e barramento isolado.
- Trabalho **EM TESTE**: falta a revisão do proprietário.
- Escopo **APROVADO**: é o OS-006 do [roadmap](../../../docs/ROADMAP.md#backlog-imediato).

**Implementação.**

- **Executável separado,** `cronos-painel-dev`, numa janela de 640 × 720. A HMI do produto não ganha nenhum controle de teste.
- **`SimuladorClient`, em C++:**
  - lê `ReadState` a cada 1 s, com prazo de 500 ms;
  - relê depois de cada alteração e a cada sinal `Doors1.Changed`, para ver na hora o que a HMI comandou;
  - uma leitura pedida durante outra fica marcada e sai assim que a anterior termina, para não mostrar um estado anterior à mudança;
  - **alterações em fila, uma por vez, na ordem pedida.** O zbus 4.0.1 despacha cada chamada recebida numa tarefa própria (`src/connection/mod.rs`, linhas 1013 a 1019, "Will spawn a task for dispatch"). Por isso a ordem de chamadas seguidas não é garantida no Core. Nos testes nunca se viu troca de ordem; a fila evita o risco com o controle deslizante, que manda dezenas de velocidades por segundo;
  - estados da conexão iguais aos da HMI: Aguardando, Conectado, Sem veículo e Sem conexão.
- **Alterações:** abrir e fechar cada porta, fonte de leitura disponível ou indisponível, condição segura confirmada ou não, velocidade de 0 a 160 km/h, botões da chave e a opção "destravar só o motorista".
  - Se o Core recusar a alteração, a mensagem dele aparece em vermelho. A alteração aceita seguinte apaga o erro.
- **Falhas que o painel injeta:** fonte indisponível e condição segura não confirmada. Core travado ou encerrado continua só nos testes automáticos (SIGSTOP e encerramento do processo).
- **`PainelDev.qml`,** com o Qt Quick Controls no estilo Material escuro:
  - botões para portas e chave; interruptores para fonte, condição segura e opção do motorista; controle deslizante e campo numérico para a velocidade;
  - os interruptores não mudam sozinhos ao clique (`checkable: false`): pedem a mudança e mostram só o que a leitura trouxer. O controle deslizante manda a velocidade enquanto é arrastado;
  - sem conexão os controles somem, em vez de mostrar valores que o painel não leu.
- **Histórico.** A primeira versão (commit `7fb5284`) usava botões próprios e seis velocidades fixas, porque o Qt Quick Controls não estava instalado. O proprietário autorizou a instalação no mesmo dia, e o painel passou a usar os controles prontos.

**Ambiente.** Instalados no Ubuntu 24.04 do WSL em 09/12/2026, com autorização do proprietário: `qml6-module-qtquick-controls` e `qml6-module-qtquick-templates`, versão `6.4.2+dfsg-4build3`, licença LGPL-3 ou GPL-2, como o restante do Qt. Comando: `apt-get install --no-install-recommends` com a versão fixada. O segundo pacote não vem como dependência do primeiro, mas sem ele o `ApplicationWindow` não carrega ("plugin qtquicktemplates2plugin not found").

**Testes.** `tst_simuladorclient` roda contra o `cronos-core` real, com leitura a cada 100 ms ou 60 s e prazo de 300 ms. Passaram 9 de 9 (7 casos, mais a preparação e o encerramento). As três suítes passaram 5 de 5 vezes seguidas, e a compilação saiu sem warnings.

| Caso | Resultado |
|---|---|
| Estado inicial | Conectado; quatro portas na ordem do contrato, fechadas e travadas; fonte disponível, condição segura, 0 km/h, opção desligada; sem erro |
| Alterações | Com a leitura periódica em 60 s: chave destrava; 25 km/h trava as quatro; opção e condição segura mudam; com a fonte indisponível, o painel ainda mostra a porta traseira esquerda aberta |
| Alteração recusada | -1 km/h e `door.trunk` mostram a mensagem do Core; a velocidade continua 0; a alteração seguinte, aceita, apaga o erro |
| Sequência rápida | 61 velocidades de 0 a 60 sem esperar resposta, depois de 60 a 0: a última vale nos dois sentidos, e a passagem pelos 20 km/h trava as quatro |
| Mudança por outro cliente | `Doors1.Unlock` feito por fora aparece no painel pelo sinal, sem esperar a leitura de 60 s |
| Core sem `--veiculo-virtual` | Sem veículo, sem portas; alteração recusada |
| Core ausente e depois iniciado | Sem conexão, sem portas; depois Conectado com o estado inicial |

**Capturas.** Programas de rascunho carregam o mesmo `dev/PainelDev.qml`. As duas primeiras usam a tela do WSLg (QPA `xcb`, OpenGL do Mesa). Na QPA offscreen o Qt cai no renderizador software, que não desenha as sombras do Material: os botões ficam sem fundo e os interruptores sem a bolinha.

- [porta traseira esquerda aberta, chave destravou, 20 km/h sem travar (porta aberta), fonte indisponível, opção ligada e velocidade -5 recusada](capturas/painel-dev.png);
- [interação simulada com o mouse](capturas/painel-dev-interacao.png): depois de a chave destravar, um clique no interruptor da fonte a deixou indisponível, e o arraste do controle deslizante levou a 91 km/h e travou as quatro portas, sem erro;
- [Core sem `--veiculo-virtual`](capturas/painel-dev-sem-veiculo.png), na QPA offscreen.

O `cronos-painel-dev` e o `cronos-hmi` também abriram na QPA offscreen com o Core em `--veiculo-virtual` e ficaram 3 s abertos, sem mensagens do QML.

**Arquivos (SHA-256).**

| Arquivo | Hash |
|---|---|
| `CMakeLists.txt` | `02aebb90…` |
| `dev/main.cpp` | `f681cd61…` |
| `dev/simuladorclient.cpp` | `385500f7…` |
| `dev/simuladorclient.h` | `77bd8e08…` |
| `dev/PainelDev.qml` | `d55323a7…` |
| `testes/tst_simuladorclient.cpp` | `d4b55402…` |

**Limitações.**

- O painel só altera; não grava nem repete cenários.
- Precisa do Qt Quick Controls. A HMI do produto não depende dele.
- Não rodou no AGL. Se ele deve ir para a imagem de bancada é uma decisão em aberto.

**Próximo passo.** Revisão do proprietário do OS-002 ao OS-006.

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
  - Os botões são `Rectangle` com `TapHandler` e papel de acessibilidade `Button`, porque o módulo QML Qt Quick Controls não estava instalado no WSL. Ele foi instalado depois, para o painel de desenvolvimento (OS-HMI-03); esta tela de testes continuou como estava. Sem 3D, animação ou acabamento visual.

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

**Próximo passo.** Revisão do proprietário. Depois, OS-006: painel de desenvolvimento sobre `org.cronos.Simulator1` (feito em 09/12, OS-HMI-03).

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

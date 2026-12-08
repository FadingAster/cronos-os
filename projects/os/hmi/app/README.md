# Cronos HMI: aplicação Qt

Esta é a tela de teste do marco 0.1. **Não é a Home aprovada** em [DESIGN.md](../DESIGN.md). Ela mostra o tempo de atividade do sistema, lido no [Cronos Core](../../core/README.md) por D-Bus.

## Executar no WSL (Ubuntu 24.04)

- **Testes:** `projects/os/testar-0.1.sh [pasta]`. O script compila o Core e a HMI fora do repositório (padrão `~/cronos-0.1`) e roda os testes num barramento de sessão isolado.
- **Ver a tela:** depois dos testes, rodar `dbus-run-session -- bash -c '~/cronos-0.1/core/release/cronos-core & ~/cronos-0.1/hmi/cronos-hmi'`. No WSLg, `GALLIUM_DRIVER=d3d12` faz a tela usar a GPU ([OS-HMI-Q3D-01](../ensaios/quick3d-mestre/README.md)).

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

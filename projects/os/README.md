# Cronos OS — plataforma de infotainment

## Direção vigente — 07/12/2026

Ver [arquitetura atual](../../docs/ARCHITECTURE.md), [roadmap vigente](../../docs/ROADMAP.md) e [design HMI](hmi/DESIGN.md). AGL/Yocto, Qt Quick/QML/Quick 3D, Core Rust monolítico modular independente via D-Bus (Qt D-Bus/C++ e zbus), MapLibre como renderizador. Desde 09/12/2026 a prioridade é o desenvolvimento funcional por fatias verticais; a primeira, das portas do veículo virtual, está no [Core](core/README.md#portas-e-travas-do-veículo-virtual) e na [aplicação Qt](hmi/app/README.md#os-hmi-02--09122026--portas-do-veículo-virtual), com o [painel de desenvolvimento](hmi/app/README.md#os-hmi-03--09122026--painel-de-desenvolvimento-os-006) do OS-006. A segunda, dos vidros e do porta-malas (OS-007), está no [Core](core/README.md#vidros-e-porta-malas-do-veículo-virtual) e na [aplicação Qt](hmi/app/README.md#os-hmi-04--09122026--vidros-e-porta-malas-os-007). Uconnect completa será retirada e guardada. O conteúdo anterior abaixo preserva as evidências e contratos históricos; Flutter HMI e a sequência de implementação centrada em uptime não são mais a direção vigente. O contrato de leitura do protótipo continua referência para os estados de disponibilidade e origem dos dados.

Objetivo: desenvolver uma plataforma própria de infotainment e gerenciamento, utilizando Linux como base e reaproveitando projetos existentes. Não desenvolver um kernel do zero. A expressão Cronos OS identifica a plataforma integrada, não um sistema operacional independente criado do zero.

## Arquitetura do ecossistema

A prioridade do Cronos OS é definir as interfaces de software antes de selecionar a placa, a tela ou a estratégia de reaproveitamento. Linux é a base planejada. AGL é candidato para avaliação. Flutter/Dart segue como a direção de HMI e Mobile, e Rust, a de serviços próprios.

```text
Veículo → CAN/diagnóstico → adaptador ─┐
Serviços do Linux → adaptadores ───────┴→ Core
                                          ├→ HMI ↔ camada gráfica ↔ tela e touch
                                          └→ API local autorizada → Mobile
```

- Os **adaptadores** traduzem dados e operações de interfaces como CAN, áudio, USB e Bluetooth para o modelo usado pelo Core. Tela e touch são integrados à camada gráfica e de entrada. A escolha de conectores, conversores, drivers e placas será feita conforme as interfaces identificadas.
- O **Core** prepara os dados, mantém estado, cuida de histórico e aplica permissões. A HMI recebe estados e serviços locais. O Mobile consome uma API autorizada, com o mesmo vocabulário de dados.
- Cada dado veicular precisa indicar valor, unidade, fonte e instante da leitura. Os clientes precisam distinguir valor atualizado, indisponibilidade e perda de conexão. Operações que alteram o estado do veículo são tratadas separadamente, com permissões e validação específicas.
- A primeira especificação deve definir um contrato de leitura entre fonte, Core e clientes. O transporte local, a distribuição Linux definitiva e a eventual adoção de KUKSA/VSS dependem desse contrato e da avaliação técnica.


- [Hardware](hardware/README.md) e [triagem da Uconnect](hardware/research/FIRMWARE_TRIAGE.md)
- [HMI e plataforma Flutter](hmi/README.md)
- [Core e dados automotivos](core/README.md)
- [Mobile](mobile/README.md)

## Plano para avaliar o AGL

O Automotive Grade Linux (AGL) é a base Linux candidata. A *custom ROM* do projeto seria uma imagem própria do Cronos OS, construída com Yocto/BitBake. Uma camada Yocto do projeto reuniria os pacotes e configurações da HMI em Flutter/Dart e do Core em Rust. A primeira imagem teria como destino `qemux86-64`. Uma imagem para a central dependerá da placa e do suporte às suas interfaces. [Visão geral da UCB](https://www.automotivelinux.org/software/unified-code-base/) · [Personalização de imagens AGL](https://docs.automotivelinux.org/en/vimba/04_Developer_Guides/02_AGL_Platform_Development/02_Modify_AGL_by_Yourself/01_Customizing_AGL_Image/)

Em 03/12/2026, a demo IVI Flutter do AGL Vimba 22.0.1 iniciou em QEMU x86-64 no Ubuntu 24.04 via WSL 2. A captura registra a tela de boas-vindas em retrato com o botão **Continue**. O teste seguinte registrou acesso à sessão QEMU pelo Brave via noVNC local e confirmou o boot no log serial. [Registro do teste](../../tools/agl-demo/README.md) · [Log de boot](../../tools/agl-demo/boot.log) · [Captura da VM](../../tools/agl-demo/tela-agl.png)

### Primeira imagem de desenvolvimento proposta

A primeira entrega proposta é uma imagem para a VM `qemux86-64` que abra a tela **Estado do sistema** do Cronos OS e mostre há quanto tempo o Linux está ligado. O tempo de atividade é um dado real da VM. Ele permite verificar o caminho do Linux até a tela e o comportamento da interface quando o serviço fica indisponível.

| Parte | Conteúdo da primeira imagem |
|---|---|
| Base AGL | Vimba 22.0.1 como referência do experimento. Reaproveitar `systemd` para iniciar o Core e `agl-compositor`, Flutter Engine e `flutter-auto` para exibir a HMI. Usar o lançador do AGL (`applaunchd`) para abrir a primeira tela como aplicativo. |
| Cronos Core | Serviço em Rust de leitura local. Ler o tempo de atividade de `/proc/uptime` e entregar uma amostra à HMI por solicitação. |
| Cronos HMI | Uma tela Flutter que consulta o Core, exibe o tempo de atividade e comunica falhas de leitura ou de conexão. |
| Camada Yocto do projeto | Receitas para empacotar a HMI e o Core, configurações de inicialização e receita de imagem para `qemux86-64`. Registrar as revisões de origem e publicar no projeto o hash, o manifesto de pacotes e o inventário de licenças da imagem gerada. |

O alvo inicial é uma VM isolada com os dados do próprio Linux. A tela inicial completa do Cronos, serviços de mídia e integração com Uconnect, CAN e Mobile têm critérios próprios. KUKSA/VSS segue em avaliação. [Perfis de imagem do AGL](https://docs.automotivelinux.org/en/vimba/01_Getting_Started/02_Building_AGL_Image/07_Available_Demo_Images/) · [Aplicativos Flutter no AGL](https://docs.automotivelinux.org/en/vimba/06_Component_Documentation/20_IVI_Application_Framework/03_Creating_a_New_Application/) · [Manual Linux de `/proc/uptime`](https://www.kernel.org/pub/linux/docs/man-pages/book/man-pages-6.17.pdf#page=3241)

### Contrato de leitura do protótipo

Em cada consulta, o Core retorna o identificador da leitura, o valor, a unidade, a fonte, o instante da amostra no relógio da VM e o estado da leitura. Para o tempo de atividade, o valor vem em segundos e a fonte é `/proc/uptime` do Linux da VM. Se o Core responder que a fonte está indisponível, a HMI mostra **Dado indisponível**. Se a consulta falhar ou expirar, mostra **Sem conexão com o Core**. Em ambos os casos, o último valor deixa de ser apresentado como atual. Uma nova resposta válida restabelece a exibição.

Para o protótipo, a proposta é trocar uma resposta JSON por consulta em um socket Unix com acesso restrito aos processos locais. A aplicação móvel poderá usar o mesmo modelo de dados por uma API autorizada quando esse caso for especificado. O transporte do protótipo será avaliado no AGL. [Sockets Unix no Dart](https://api.dart.dev/dart-io/InternetAddressType-class.html)

### Sequência de implementação

1. Criar o Core com essa leitura e a tela Flutter correspondente. Usar a demo existente como ambiente de referência. Abrir um aplicativo da demo é uma verificação opcional da interação no noVNC.
2. Testar a tela do Cronos com o Core disponível, depois interromper e reiniciar o serviço. Verificar que o valor aumenta, que a tela informa a perda de conexão e que a leitura volta após o restabelecimento. Testar também a resposta de fonte indisponível com uma entrada de teste.
3. Empacotar os dois componentes na camada Yocto e gerar a imagem. O perfil `agl-ivi-image-flutter` é o candidato a base da receita, sujeito à verificação dos componentes gráficos e do lançador. A imagem passa no teste quando inicia na VM, abre a tela do Cronos e repete os resultados do passo anterior usando os pacotes da imagem. Escolher um ambiente Linux com espaço adequado antes do build.

### Componentes do AGL recomendados para o Cronos

As prioridades abaixo são sugestões para a imagem própria. AGL Vimba 22.0.1 é a referência da comparação. O perfil de demonstração agrupa recursos, por exemplo Flutter, a infraestrutura de aplicativos, PipeWire, KUKSA e SELinux. A receita do Cronos deve expressar o que a imagem precisa e a lista de pacotes gerada pelo Yocto mostrará também as dependências incluídas. [Recursos de build do AGL Vimba](https://docs.automotivelinux.org/en/vimba/01_Getting_Started/02_Building_AGL_Image/04_Initializing_Your_Build_Environment/)

| Área | Componentes candidatos | Prioridade proposta e motivo |
|---|---|---|
| Sistema e interface | `systemd`, `journald`, `agl-compositor` (Wayland), Flutter Engine e `flutter-auto` | **Primeira imagem.** Iniciar e diagnosticar o Core e exibir a interface Flutter. |
| Lançador | `applaunchd` | **Primeiro teste**, se abrirmos a tela do Cronos pelo menu do AGL. A escolha do lançador da imagem final depende da forma de iniciar a interface própria. [Integração de aplicativos no AGL](https://docs.automotivelinux.org/en/vimba/06_Component_Documentation/20_IVI_Application_Framework/03_Creating_a_New_Application/) |
| Áudio e Bluetooth | PipeWire, WirePlumber, ALSA e BlueZ | **Primeira integração de multimídia.** Testar reprodução e volume com o dispositivo de áudio disponível. Depois testar pareamento e reprodução Bluetooth. Chamadas e microfone pedem testes próprios. [Arquitetura de áudio do AGL](https://docs.automotivelinux.org/en/vimba/06_Component_Documentation/02_Sound_Service/02_Instrument_Cluster_Sound_Management/) |
| Conectividade | ConnMan e suporte de hardware a Wi-Fi/Ethernet | **Quando houver um caso de rede**, como consulta pelo Cronos Mobile. A API e as permissões de acesso são parte da integração. |
| GPS, rádio e câmera | `gpsd`, serviço de rádio do AGL e suporte a captura de vídeo no Linux | **Após identificar as fontes em bancada.** Validar receptor GPS, sintonizador e interface de vídeo conforme a necessidade. GPS fornece posição. Mapas e navegação exigem um aplicativo e dados próprios. Android Auto e CarPlay são integrações de projeção com requisitos próprios. |
| Dados veiculares | KUKSA Databroker e COVESA VSS, com uma fonte de dados validada | **Opcional.** Avaliar quando houver sinais identificados e um benefício para os clientes que precisam consumi-los. O Databroker distribui valores segundo um modelo de sinais. A identificação e a decodificação da fonte do Fiat pertencem ao adaptador. [Eclipse KUKSA Databroker](https://github.com/eclipse-kuksa/kuksa-databroker) |

Evitaria incluir na primeira imagem uma segunda pilha gráfica para outra HMI (Qt ou HTML5), todos os aplicativos da demo, os perfis completos de painel digital, gateway ou telemática e a virtualização de múltiplos sistemas dentro da central. Essas opções atendem a outros alvos e ampliam o conjunto de dependências que precisamos testar. O assistente de voz do AGL fica para quando houver um caso de uso e um teste de microfone, idioma e desempenho. [Perfis de demonstração](https://docs.automotivelinux.org/en/vimba/01_Getting_Started/02_Building_AGL_Image/07_Available_Demo_Images/) · [Camadas Yocto do AGL](https://docs.automotivelinux.org/en/vimba/04_Developer_Guides/02_AGL_Platform_Development/01_AGL_Yocto_Layers/01_Overview/) · [Assistente de voz do AGL](https://docs.automotivelinux.org/en/vimba/06_Component_Documentation/04_Misc_Service/02_agl_voice_agent_assistant/)

### Evidências do planejamento em 05/12/2026

| ID e componente | Evidência e método | Resultado, limite e próxima ação |
|---|---|---|
| `OS-AGL-01` · demo IVI · CONFIRMADO / VALIDADO para boot / APROVADO para avaliação local | Revisar o registro `AGL-DEMO-001` e conferir no log a versão `22.0.1`, o alvo `qemux86-64` e o início de `flutter-ics-homescreen.service`. Usar `Get-FileHash -Algorithm SHA256` para comparar a imagem compactada com o hash registrado. [Registro e método](../../tools/agl-demo/README.md#agl-demo-001--03122026--cronos-os--hmi) | A imagem local confere com o SHA-256 registrado. O log confirma boot e início da HMI de demonstração no QEMU. A sequência de cliques após a tela de boas-vindas segue por verificar com o atalho existente. |
| `OS-AGL-02` · compilação · CONFIRMADO / EM PESQUISA / SUGERIDO | Consultar o guia do AGL Vimba e medir o espaço livre com `[System.IO.DriveInfo]::new('C').AvailableFreeSpace`. [Requisitos do AGL Vimba](https://docs.automotivelinux.org/en/vimba/01_Getting_Started/02_Building_AGL_Image/02_Preparing_Your_Build_Host/) | O guia recomenda Linux nativo e pelo menos 300 GB livres para a demo Flutter completa. A unidade `C:` reportou 86,9 GB livres nesta sessão. O tamanho de uma imagem própria e o consumo do seu build seguem por medir. Antes de compilar, verificar disco, RAM e distribuição Linux disponíveis para o build escolhido. |
| `OS-AGL-03` · acesso ao WSL · CONFIRMADO / EM PESQUISA / APROVADO para avaliação local | Na sessão Windows AMD64 de 05/12/2026, consultar o WSL com `wsl.exe --list --verbose`. Conferir o atalho e o script de 03/12/2026. [Atalho Windows](../../tools/agl-demo/Iniciar-AGL.cmd) · [Script QEMU/noVNC](../../tools/agl-demo/iniciar-agl.sh) | A listagem no terminal atual retornou `E_ACCESSDENIED`. O atalho chama o QEMU dentro do Ubuntu pelo WSL e abre o visualizador local na porta 6080. Verificar a sessão interativa pelo atalho quando o teste for retomado. |
| `OS-AGL-04` · componentes da demo · CONFIRMADO / EM PESQUISA / SUGERIDO | Em 05/12/2026, consultar com `rg` o manifesto local da demo x86-64 Vimba 22.0.1 e conferir o SHA-256 com `Get-FileHash`. [Manifesto da demo](../../tools/agl-demo/agl-ivi-demo-flutter-qemux86-64.manifest) · [Hashes e fontes](../../tools/agl-demo/README.md) | O manifesto registra `flutter-auto` 2.0, Flutter Engine 3.38.3, `agl-compositor` 0.0.24, `applaunchd` 2.0 e `systemd` 259.5. As versões e revisões completas constam no manifesto. A lista confirma o conteúdo da demo. A próxima verificação é executar a HMI e o Core próprios com as permissões e o perfil de imagem escolhidos. |
| `OS-AGL-05` · mídia, rede e dados · CONFIRMADO no manifesto / EM PESQUISA / SUGERIDO | Em 05/12/2026, buscar os nomes de pacote no manifesto x86-64 Vimba 22.0.1 com `rg`. Consultar o agrupamento de recursos da versão na documentação. [Manifesto da demo](../../tools/agl-demo/agl-ivi-demo-flutter-qemux86-64.manifest) · [Configuração do build](https://docs.automotivelinux.org/en/vimba/01_Getting_Started/02_Building_AGL_Image/04_Initializing_Your_Build_Environment/) | O manifesto inclui PipeWire 1.6.8, WirePlumber 0.5.14, BlueZ 5.86, ConnMan 2.0, `gpsd` 3.27.5 e KUKSA Databroker 0.7.1. A evidência é de conteúdo da imagem. Depende de teste próprio para uso no Cronos. O primeiro ensaio sugerido de multimídia é reproduzir áudio e ajustar o volume. |

O teste de interação pode ser retomado com [Iniciar-AGL.cmd](../../tools/agl-demo/Iniciar-AGL.cmd). O build com Yocto tem requisitos próprios e pode ocorrer em outro ambiente Linux.

O ensaio de multimídia na VM confirmou reprodução pelo PipeWire e variação de volume na captura do QEMU. O AGL ligou o Bluetooth Intel do notebook pelo repasse USB e completou um pareamento com o Motorola. Os ensaios seguintes registraram falhas de autenticação e a reprodução Bluetooth segue por validar. [Teste de áudio](../../tools/agl-demo/README.md#agl-demo-002--05122026--áudio-e-bluetooth-na-vm) · [Pareamento confirmado](../../tools/agl-demo/README.md#agl-demo-008--05122026--pareamento-confirmado-na-vm) · [Repetição e falhas](../../tools/agl-demo/README.md#agl-demo-009--05122026--repetição-e-agente-d-bus)

O controle direto no WSL confirmou um pareamento pelo mesmo USB/IP. A comparação de versões identificou diferenças simultâneas no kernel, no BlueZ e no caminho de acesso ao adaptador da VM. A próxima prova proposta usa na VM o mesmo fluxo de pareamento iniciado pelo agente D-Bus, com evidências separadas para autenticação e música. [Análise das versões e falhas](../../tools/agl-demo/README.md#agl-demo-012--05122026--análise-das-versões-e-das-falhas)

O desenvolvimento prioriza os componentes próprios do Cronos OS. A reprodução por Bluetooth ficou opcional até surgir uma necessidade de integração. O primeiro incremento é a leitura de estado do sistema pelo [Cronos Core](core/README.md).

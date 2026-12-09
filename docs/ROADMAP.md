# Roadmap e pesquisa

## Prioridade vigente — desenvolvimento funcional incremental (09/12/2026)

**Aprovado pelo proprietário:** a Home já tem requisitos suficientes para iniciar implementação funcional. Não aguardar o adaptador CAN nem o planejamento de todas as telas. Desenvolver por fatias verticais (contrato, Core, adaptador virtual, IPC, HMI e testes), mantendo a arquitetura Qt Quick/QML + Qt D-Bus/C++ mínimo + Rust/zbus + AGL/Yocto. Planejar as demais telas antes de implementar suas funções. As frentes podem avançar em paralelo; as tarefas abaixo são identificadores de trabalho, não releases ou prazos.

**Base existente:** serviço de uptime Rust/D-Bus em `projects/os/core/src/main.rs`, cliente Qt e script `projects/os/testar-0.1.sh`; revisar evidências de execução antes de repetir ensaios. Master 3D oficial v5 r38 preservado; importação e pivôs ensaiados em Qt 6.4.2, correção de cor linear/sRGB e validação Qt 6.12/AGL pendentes. Home e Parking Assist definidos em [DESIGN.md](../projects/os/hmi/DESIGN.md). Não confundir mockup, código existente, compilação e teste efetivamente executado.

### Fases e critérios de saída

| Fase | Entrega | Critério de saída |
|---|---|---|
| 01 — Fundação funcional | Validar testes do 0.1, IPC assíncrono e recuperação; definir contrato veicular mínimo | Evidências reproduzíveis de comunicação, indisponibilidade e reconexão |
| 02 — Veículo virtual | Adaptador simulado, portas/travas primeiro, depois vidros, mala, capô (leitura), iluminação, esterçamento, pneus e estado geral; painel de testes | Estados e eventos verificáveis; comandos simulados confirmados/rejeitados; origem identificada; sem acesso físico |
| 03 — Telemetria | Combustível/autonomia, temperaturas, tensão, consumo, viagem, históricos e qualidade dos dados | Testes de unidades, valores inválidos, obsolescência e falhas; medições simuladas claramente marcadas |
| 04 — Home funcional | Shell QML, layout aprovado, widgets reativos/personalizáveis, arco, gestos, cena central, temas e mídia | Fluxo funcional revisado; Master preservado; desempenho medido no ambiente identificado |
| 05 — Parking Assist | Quatro sensores virtuais, seis níveis, ré automática, retorno, falhas | Manobra virtual reproduzível; indisponibilidade distinta de ausência de obstáculo; avisos originais independentes |
| 06 — Serviços reais independentes de CAN | Áudio/Bluetooth, mídia, GNSS, MapLibre, conectividade e persistência; planejar telas correspondentes | Serviços integrados e testados; avaliar licenças, versões e dependências antes de adotar |
| 07 — Cronos CAN (paralelo quando hardware disponível) | Validar adaptador/bancada e modo somente escuta, inventariar redes, mapear sinais confirmados, integrar adaptador real somente leitura | Evidências de sinais, escalas e condições; desconexão e falhas testadas; nenhuma atuação nesta fase |
| 08 — AGL e hardware | Validar Qt/AGL cedo, imagem Yocto, serviços supervisionados, SBC, tela, alimentação e áudio | Boot/recuperação na VM e depois no alvo; medições de recursos, estabilidade e instalação reversível |
| 09 — Recursos avançados | Engine View, Light Studio, Orbital Environment geográfico, Sound Studio, inicialização cinematográfica, diagnóstico, Mobile e assistente conforme planejamento | Escopo aprovado por domínio; validação separada; não são requisitos da primeira versão estável |

A primeira versão estável exige funções essenciais aprovadas, testes de regressão, recuperação, segurança, desempenho e independência dos sistemas originais. Atuação real é uma frente posterior e condicionada à autorização explícita, capacidade física comprovada e validação especializada quando aplicável. Não presumir TPMS direto, posição de vidro, sinais de direção ou controle individual de lâmpadas. Efeitos físicos decorativos somente em ambiente privado/controlado com veículo estacionado. Preservar backlogs independentes de ECU, BCM e CAN.

### Backlog imediato

| ID | Entrega | Dependência |
|---|---|---|
| OS-001 | Validar fundação Rust/Qt/D-Bus existente | Código atual |
| OS-002 | Contrato tipado mínimo de estados de portas/travas e comandos simulados | OS-001 |
| OS-003 | Adaptador de veículo virtual mínimo | OS-002 |
| OS-004 | Estados das quatro portas e travamento/destravamento simulado | OS-003 |
| OS-005 | Cliente Qt/QML provisório para leitura e comandos | OS-004 |
| OS-006 | Painel de desenvolvimento para alterar estados e injetar falhas | OS-003 |
| OS-007 | Vidros e porta-malas | OS-004 |
| OS-008 | Iluminação e esterçamento | OS-003 |
| OS-009 | Telemetria e histórico | OS-003 |
| OS-010 | Widgets funcionais da Home | OS-009 |
| OS-011 | Integração visual do GLB existente e validação Qt/AGL | OS-005; dependências gráficas |
| OS-012 | Interações da Home e personalização | OS-011 e contratos correspondentes |
| OS-013 | Parking Assist funcional | OS-003; contrato de ré e sensores |
| OS-014 | Mídia | Fundação funcional |
| OS-015 | Navegação | Fundação funcional |

### Primeira tarefa autorizada — OS-001 a OS-005: Door System (veículo virtual)

**Objetivo:** uma fatia vertical mínima que permita consultar as quatro portas e solicitar travamento/destravamento de um veículo virtual por Qt/QML, recebendo confirmação do Core. Não implementar as próximas tarefas nesta sessão. Manter o uptime existente e a arquitetura; não alterar Master v5 r38, CAN, firmware, main ou sistemas físicos.

1. Ler AGENTS.md, SAFETY.md, ARCHITECTURE.md, DESIGN.md e este roadmap. Inspecionar git status, branch, commits, estrutura real e ambiente. Preservar trabalho existente e usar branch de desenvolvimento ou branch derivada, sem merge automático. Não sobrescrever alterações de outros agentes.
2. Verificar evidências e executar, se ambiente permitir, `projects/os/testar-0.1.sh` e testes existentes. Registrar comandos e resultados reais. Não instalar ferramentas sem autorização. Se bloqueado, documentar causa e executar apenas verificações disponíveis; não alegar validação completa.
3. Definir contrato tipado/versionado mínimo D-Bus coerente com o serviço existente: identidade das quatro portas, estado aberto/fechado/desconhecido, estado de trava confirmado (separado da abertura), origem simulada, validade/disponibilidade e instante da observação. Definir notificações e semântica de comando explícito de travar/destravar, rejeição, timeout e confirmação; não usar toggle implícito nem otimisticamente representar sucesso. A granularidade de travamento físico do Cronos permanece desconhecida.
4. Implementar estado em memória, adaptador simulado determinístico e regras mínimas testáveis. Simular mudanças de abertura e indisponibilidade por fixtures ou mecanismo de teste isolado. Separar o caminho de leitura do de comando; não adicionar adaptador CAN, transmissão, identificadores físicos, nem comportamento real inferido. Comandos apenas em modo de desenvolvimento/simulação, rejeitados quando indisponível ou condição segura simulada não comprovada. Não repetir comandos automaticamente após desconexão.
5. Expor pelo serviço Rust/zbus e integrar cliente Qt D-Bus assíncrono/C++ mínimo; tela QML provisória com quatro estados, controle de travas e indicação evidente de SIMULAÇÃO, conexão, pendência, confirmação e rejeição. Sem 3D, animações ou refinamento visual nesta entrega.
6. Testar estados iniciais, mudanças independentes das portas, travar/destravar, comando rejeitado, fonte indisponível, timeout quando aplicável, Core ausente, interrupção, reconexão, ausência de sucesso falso, origem simulada e regressão do uptime. Preferir barramento de sessão isolado e fixtures reproduzíveis.
7. Documentar contrato, execução e resultados; atualizar situação dos IDs com evidência. Relatar arquivos alterados, testes aprovados/falhos/não executados, limitações e próxima tarefa OS-006. Commit somente na branch de trabalho, sem merge em main.

**Aceite:** Core e HMI demonstram o ciclo solicitação → validação → execução simulada → confirmação/evento → atualização visual, e distinguem falha de sucesso. Testes de regressão e recuperação executados e documentados para declarar validado. Se ambiente impedir, entregar código/testes e marcar bloqueio explicitamente. A implantação no veículo real não faz parte desta entrega.

**Situação em 09/12/2026.** Os testes rodaram no Ubuntu 24.04 do WSL2 (Qt 6.4.2, Rust 1.75, D-Bus 1.14.10), num barramento de sessão isolado. Nada rodou no AGL nem no veículo.

| ID | Situação | Evidência |
|---|---|---|
| OS-001 | **VALIDADO** no WSL: `testar-0.1.sh` repetiu os 2 testes do `cargo` e os 7 do QtTest de 08/12 antes de qualquer mudança | [Core](../projects/os/core/README.md), [aplicação Qt](../projects/os/hmi/app/README.md) |
| OS-002 | **EM TESTE**: contrato `org.cronos.Doors1` (leitura, `Lock`/`Unlock`, sinal `Changed`) definido e conferido com `dbus-send` | [Contrato](../projects/os/core/README.md#portas-e-travas-do-veículo-virtual) |
| OS-003 | **EM TESTE**: veículo virtual em memória e determinístico, com controle por `org.cronos.Simulator1` | 5 testes do `cargo` |
| OS-004 | **EM TESTE**: quatro portas, travar/destravar confirmado ou rejeitado | 2 testes do `cargo` e o `dbus-send` |
| OS-005 | **EM TESTE**: cliente Qt D-Bus e painel QML provisório | 10 casos do QtTest, passaram 5 de 5 vezes; [capturas](../projects/os/hmi/app/README.md#os-hmi-02--09122026--portas-do-veículo-virtual) |
| OS-006 | **EM TESTE**: painel de desenvolvimento `cronos-painel-dev`, separado da HMI, sobre `Simulator1` (com o novo `ReadState`) | 7 casos do QtTest, passaram 5 de 5 vezes; interação com o mouse conferida na tela do WSLg; [capturas](../projects/os/hmi/app/README.md#os-hmi-03--09122026--painel-de-desenvolvimento-os-006) |
| OS-007 | **EM TESTE**: quatro vidros e porta-malas no `org.cronos.Body1`. Vidro com posição informada ou não, o que dá resposta `confirmed` ou `sent`. Porta-malas só abre e só parado. Antiesmagamento e chave em MAR simulados. Painel na tela de testes e controles no painel de desenvolvimento | 7 testes novos do `cargo` (21 no total); 12 casos do `tst_carroceriaclient` e o `tst_simuladorclient` ampliado, 5 de 5 vezes; `dbus-send`; [Core](../projects/os/core/README.md#vidros-e-porta-malas-do-veículo-virtual), [capturas](../projects/os/hmi/app/README.md#os-hmi-04--09122026--vidros-e-porta-malas-os-007) |

O ciclo do aceite foi demonstrado no WSL: solicitação → validação → execução simulada → confirmação e sinal → atualização da tela. Falha e sucesso aparecem separados. A regressão do uptime passou. Para declarar validado faltam a revisão do proprietário e a execução no AGL (fase 08). Limitação conhecida: um comando que expira na HMI ainda pode ser executado depois, se o Core estava travado e voltar; a tela não mostra sucesso nesse caso. Detalhes no [Core](../projects/os/core/README.md#portas-e-travas-do-veículo-virtual).

~~**Ponto de retomada:** a revisão do proprietário encerra OS-002 a OS-006. O próximo item do backlog que não depende do carro é escolha do proprietário: OS-007 (vidros e porta-malas), OS-008 (iluminação e esterçamento) ou OS-009 (telemetria e histórico).~~ Substituído em 09/12: o proprietário seguiu a recomendação e escolheu o OS-007, feito no mesmo dia.

**Ponto de retomada (09/12/2026):** a revisão do proprietário encerra OS-002 a OS-007. O próximo item do backlog que não depende do carro é escolha do proprietário: OS-008 (iluminação e esterçamento) ou OS-009 (telemetria e histórico). Continuam em aberto:

- a falha parcial do travamento: com 3 de 4 portas travadas, o comando é confirmado ou rejeitado?
- o atraso de resposta e a porta com leitura desconhecida, como falhas do simulador;
- o intervalo entre dois toques da chave e a leitura periódica de 1 s, adiados pelo proprietário.

Antes do OS-006, o proprietário pediu uma pesquisa sobre os sistemas do carro. A primeira rodada, feita no manual oficial, está em [VEH-MAN-01](VEHICLE.md#211-comportamento-documentado-no-manual-oficial-linha-2024). Achados:

- abrir só a porta do motorista é uma opção de menu documentada;
- o carro trava sozinho a cerca de 20 km/h;
- o painel indica "porta aberta" sem dizer qual. Isso é um risco para o contrato por porta;
- a Uconnect abaixa o volume durante o apito da ré.

Próximos passos, nesta ordem:

1. As observações do proprietário no carro, listadas no VEH-MAN-01. Feitas em parte em 09/12 (VEH-OBS-01). Faltam o menu "Portas e Travas" do painel e os menus da Uconnect.
2. O suplemento da Uconnect. **Feito em 09/12** com o manual da Uconnect 7" do Argo, porque não há um publicado para o Cronos 2024 ([VEH-UCO-01](VEHICLE.md#212-configurações-do-carro-que-passam-pela-uconnect)). Sem a Uconnect, o carro perde três coisas:
   - o ajuste "só som / som + arcos" do sensor de ré;
   - a exibição de chamadas e navegação no painel;
   - a redução do volume durante o apito do sensor.
3. O ajuste do veículo virtual. **Feito em 09/12**:
   - velocidade e travamento automático a 20 km/h;
   - botões da chave;
   - opção "destravar só o motorista", desligada por padrão.

   Os testes passaram no WSL: 14 do `cargo` e 12 casos do QtTest, em 5 de 5 rodadas. Ver o [Core](../projects/os/core/README.md#portas-e-travas-do-veículo-virtual).
4. O OS-006, o painel de desenvolvimento sobre `org.cronos.Simulator1`. **Feito em 09/12** ([OS-HMI-03](../projects/os/hmi/app/README.md#os-hmi-03--09122026--painel-de-desenvolvimento-os-006)).
5. O OS-007, vidros e porta-malas, escolhido pelo proprietário. **Feito em 09/12** ([OS-HMI-04](../projects/os/hmi/app/README.md#os-hmi-04--09122026--vidros-e-porta-malas-os-007)).

---

## Histórico — prioridade de planejamento de interfaces (07/12/2026)

**Decisão aprovada pelo proprietário:** primeiro planejar quais telas existem e o que cada uma contém, aprovar componentes e composição; só depois discutir e executar a implementação. A sequência de marcos abaixo desta seção, que começava por IPC/uptime, fica como histórico e lista de verificações técnicas, não como prioridade imediata. Preservar testes anteriores e backlogs independentes de ECU, BCM e CAN.

| Ordem | Frente | Estado / critério de avanço |
|---|---|---|
| 1 | Planejamento visual por tela | Em andamento. Home: componentes, layout, personalização, indicador central, interações, Modo Exploração e mídia definidos em 08/12/2026. Parking Assist aprovado visualmente. Ver [design HMI](../projects/os/hmi/DESIGN.md) |
| 2 | Consolidar composição e funcionalidades | Fechar o acabamento dos temas da Home (paletas Horizon e Sapphire sem aprovação). Próxima tela sugerida: navegação completa. Demais telas conforme aprovação |
| 3 | Prototipar interfaces Qt | Shell, componentes reutilizáveis, dados simulados identificados, estados e navegação; somente após autorização para implementar |
| 4 | Contratos e Core progressivo | Contratos por caso de uso, Rust/zbus e Qt D-Bus; aproveitar leitura de uptime já existente, validar IPC real e falhas se ainda não comprovados. Definir contratos junto às telas, não em bloco tardio |
| 5 | Integração e AGL | Integração de serviços nativos, MapLibre e demais dependências conforme necessidade; build/boot em VM, empacotamento Yocto, testes e medições |
| 6 | Hardware / veículo | Seleção e bancada, proteção, leitura passiva validada, preservação das funções originais e reversibilidade; sem atuação não autorizada |

A avaliação técnica de Qt/AGL, MapLibre e licenças deve ocorrer cedo na fase de implementação; não é pré-requisito para continuar o planejamento visual. Hardware, Master 3D e demais frentes podem avançar independentemente. Sem datas/release prometidos. Não declarar a HMI implementada com base em mockups.

**Ensaio adiantado do marco 0.3 (08/12/2026).** Com o mestre v5 r38 declarado oficial, o proprietário escolheu ensaiar o GLB no Qt Quick 3D antes dos demais passos. O resultado está em [OS-HMI-Q3D-01](../projects/os/hmi/ensaios/quick3d-mestre/README.md):

- a importação funciona, com hierarquia e pivôs corretos;
- as cores precisam de conversão de linear para sRGB;
- a imagem AGL precisará de `qtquick3d`.

O ensaio usou Qt 6.4.2 em desktop. Os critérios de saída do 0.3 continuam abertos para o Qt 6.12 e para o alvo. O próximo ensaio técnico sugerido é repetir o teste com Qt 6.12. À época, a ordem 1 e 2 da tabela acima não mudou; a prioridade vigente de 09/12 substitui essa sequência.

**Marco 0.1 iniciado (08/12/2026).** O proprietário pediu para começar o software do Cronos OS. A entrega segue a [lista do 0.1](#próxima-entrega-01--uma-fatia-vertical-mínima):

| Passo | Situação |
|---|---|
| 1. Ferramentas | Qt 6.4.2, CMake 3.28.3, Rust 1.75 e D-Bus 1.14.10 no WSL. O zbus 4.0.1 compila com dependências travadas |
| 2. Interface D-Bus | `org.cronos.System1.ReadUptime`, com nomes provisórios. Ver [OS-CORE-02](../projects/os/core/README.md) |
| 3. Serviço permanente | Feito, com a mesma leitura de `/proc/uptime` |
| 4. Aplicação Qt | Cliente assíncrono e tela de teste, que não é a Home. Ver [OS-HMI-01](../projects/os/hmi/app/README.md) |
| 5. Testes | Leitura válida, fonte indisponível, Core ausente, Core encerrado, reconexão e Core travado: todos passaram no WSL |
| 6. AGL | Pendente. Precisa de uma imagem AGL com Qt; a VM testada é a demo Flutter |
| 7. Revisão | Pendente, a cargo do proprietário |

## Histórico — proposta de sequência anterior (não vigente como prioridade)

## Roadmap incremental do Cronos OS — proposta de 07/12/2026

**Escopo:** plano para revisão do proprietário na branch de desenvolvimento, sem merge automático. Versões são rótulos de marcos sugeridos, não datas, releases existentes ou requisitos fechados. Preservar os backlogs independentes de ECU, BCM e CAN. A [arquitetura atual](ARCHITECTURE.md#arquitetura-inicial-do-cronos-os--07122026) prevalece sobre propostas históricas de Flutter na HMI e reaproveitamento da Uconnect.

### Ponto de partida

- Arquitetura definida: Qt Quick/QML/Quick 3D, cliente Qt D-Bus/C++ mínimo, Core Rust monolítico modular em processo independente com zbus; AGL/Yocto. Sem CXX-Qt inicialmente.
- Evidências anteriores: boot da demo Flutter AGL em QEMU, leitura de uptime pelo executável Rust na VM, ensaios de áudio e pareamento Bluetooth (reprodução Bluetooth pendente), ativos Blender/GLB disponíveis. Não equivalem a validação da HMI Qt ou da integração veicular.
- Core atual é executável de leitura única, não serviço permanente. Contrato D-Bus, build Qt, imagem própria e hardware continuam pendentes. Não presumir desempenho ou compatibilidade.

| Marco proposto | Entrega | Critério de saída |
|---|---|---|
| 0.1 Fundação funcional | Serviço Rust/zbus somente leitura, cliente Qt D-Bus assíncrono, shell mínimo e Home com uptime real | Build reproduzível; chamadas válidas, fonte indisponível, perda de conexão e recuperação verificadas; HMI continua responsiva |
| 0.2 Home e identidade visual | Adaptar o design existente à HMI Qt, navegação básica e componentes/temas necessários | Revisão visual do proprietário; navegação e redimensionamento funcionam; sem dados veiculares apresentados como reais |
| 0.3 Integração 3D | Importar ativo GLB existente no Qt Quick 3D; materiais, iluminação, animações compatíveis com a hierarquia | Renderização validada; medir CPU/GPU/RAM e tempos de quadro; preservar mestre Blender |
| 0.4 Primeira imagem Cronos OS | Receitas Yocto e inicialização Core/HMI via infraestrutura AGL | Boot em VM, HMI abre automaticamente e mantém os testes do 0.1; documentar manifesto, licenças e hashes |
| 0.5 Multimídia | Integrar reprodução, volume e Bluetooth usando PipeWire/WirePlumber/BlueZ | Reprodução, volume, reconexão e comportamento em falha testados; sem reimplementar serviços existentes |
| 0.6 Veículo virtual | Adaptador simulado com telemetria e estados; interface veicular e alertas de teste | Estados válidos/indisponíveis/obsoletos distinguíveis, simulação identificada e isolada |
| 0.7 Navegação e conectividade | Selecionar soluções existentes de GPS/mapas e rede conforme casos de uso | Funcionalidade e dependências verificadas; conectividade autorizada, sem exposição de CAN |
| 0.8 Hardware embarcado | Seleção e validação de SBC, tela, áudio, alimentação e interfaces físicas em bancada | Compatibilidade de drivers, recursos, temperatura, boot, desligamento e proteção avaliados |
| 0.9 Integração veicular | Inventário e aquisição passiva verificada de sinais, integração somente leitura inicialmente | Validar sinais e independência de funções originais; sem atuação, firmware experimental ou instalação não autorizada |
| 1.0 Primeira versão estável | Conjunto de funções essenciais aprovado, integração e recuperação | Testes de estabilidade, regressão, falhas, segurança, desempenho e reversibilidade; validação especializada quando necessária |

Marcos podem sobrepor-se; especialmente, verificar compatibilidade Qt/AGL cedo (0.1), antes de investir em refinamento gráfico. Pesquisa de hardware pode avançar em paralelo. A versão 1.0 não exige concluir todos os retrofits, assistente de voz, Mobile ou atuação no veículo. Novas prioridades dependem de aprovação.

### Próxima entrega: 0.1 — uma fatia vertical mínima

1. Verificar ferramentas/versões e disponibilidade de Qt Quick, Qt D-Bus, Rust/zbus e perfil AGL; definir ambiente Linux de teste e CI somente conforme necessidade.
2. Especificar uma interface D-Bus tipada, versionada e somente leitura para uptime: nome do serviço, caminho, método/propriedades, valor/unidade/fonte/instante/disponibilidade, timeout e permissões. Para testes locais, considerar barramento de sessão isolado; definir política do barramento de produção antes do empacotamento.
3. Reaproveitar a leitura de /proc/uptime e convertê-la em serviço permanente. Separar apenas o módulo de leitura e a fronteira D-Bus necessários.
4. Criar a aplicação Qt Quick mínima com cliente Qt D-Bus/C++ assíncrono, estado reativo e primeira Home exibindo uptime e conexão. Sem criar módulos vazios, protocolo JSON próprio ou CXX-Qt.
5. Testar leitura válida, erro da fonte, Core ausente no início, interrupção durante execução, reconexão e interface responsiva. Testes automatizados mínimos e instruções de execução; CI se viável.
6. Validar uma execução Qt/IPC no AGL tão cedo quanto possível. Registrar bloqueios de ambiente/licenciamento sem alegar resultados não medidos. A integração completa da imagem é marco posterior.
7. Revisar a entrega antes de iniciar o refinamento visual completo; nenhuma alteração na main sem aprovação explícita do proprietário.

Fora do 0.1: CAN real, comandos de atuação, Mobile, voz, GPS completo, migração de firmware, compras, imagem Yocto completa e acabamento definitivo do modelo 3D. Não instalar ferramentas nem realizar ações físicas sem autorização. Seguir [SAFETY.md](SAFETY.md) e [AGENTS.md](../AGENTS.md).

## Histórico do planejamento anterior

O conteúdo abaixo preserva os registros anteriores. Propostas incompatíveis com a arquitetura de 07/12/2026 ficam como histórico, não como instrução atual.

## Critérios para avançar no Cronos OS

Priorizar a arquitetura de software do ecossistema. Definir o contrato de leitura entre fontes, Core, HMI e Mobile e avaliar a base Linux. Mapear as dependências das funções originais à medida que entrarem no escopo. A investigação de firmware e as escolhas físicas avançam quando houver uma pergunta de integração específica.

O veículo já dispõe de sensores de estacionamento traseiros, conforme informado pelo proprietário. O comportamento existente pode servir de referência quando houver uma necessidade de integração. Se for preciso identificar os sinais que a central recebe, a frente CAN avaliará uma captura passiva sincronizada com a observação da interface original, com o veículo em condições controladas. A observação de uma conexão do celular tem escopo de USB, áudio e projeção. A origem dos sinais de estacionamento ainda precisa ser verificada.


## 9. Backlogs independentes e próximos marcos

Os marcos abaixo são propostas iniciais, não prazos nem fases globais.

| Frente | Primeiro marco verificável | Próximos marcos condicionais |
|---|---|---|
| Hardware / OS | Inventário e análise offline do pacote Uconnect | Identificação de hardware; prova de reaproveitamento em bancada; escolha da placa e integração |
| HMI / Core | Especificar o contrato de leitura entre fontes, Core, HMI e Mobile | Testar AGL/embedders, APIs, KUKSA opcional, áudio e demais integrações |
| CAN | Inventário da topologia e requisitos de observação da rede | Captura passiva autorizada, DBC validado e diagnóstico próprio |
| ECU | Identificação exata da central e pesquisa de métodos de leitura | Backup verificável; bancada; análise de firmware; estudo de calibração |
| BCM | Inventário de módulos, funções e documentação | Análise de configurações; testes em bancada; retrofits compatíveis |
| Mobile | Definição dos casos de uso e contrato de dados | Consulta local; histórico; eventual conexão remota segura |

A triagem offline da Uconnect está registrada no relatório de hardware. Cada frente pode avançar conforme suas dependências técnicas e prioridades.

## 10. Tarefa inicial para o Codex

**Escopo desta primeira sessão: inventário, organização mínima, análise offline e relatório. Não implementar o sistema completo.**

1. Inspecionar a pasta de trabalho, repositório, documentação, arquivos existentes e ambiente local. Não assumir nomes ou caminhos. Limitar a busca ao projeto e locais autorizados; não vasculhar dados pessoais.
2. Registrar estado do Git e preservar trabalho existente. Propor e realizar somente a organização documental mínima não destrutiva. Usar este documento como referência para `docs/PROJECT.md` (ou equivalente existente) e consolidar `AGENTS.md` sem apagar regras válidas.
3. Identificar ferramentas e testar disponibilidade de Ghidra, Java/JDK, REA, Python, 7-Zip, Binwalk e demais recursos pertinentes. Registrar versões, caminhos, códigos de saída e erros. Não instalar dependências nesta sessão sem aprovação.
4. Localizar o pacote de atualização Uconnect mencionado. Se não for encontrado, registrar o bloqueio e pedir o caminho no relatório; não substituir por arquivo aleatório.
5. Registrar caminho relativo, procedência conhecida, nome, tamanho, extensão, SHA-256 e data observável do pacote. Manter o original intacto; trabalhar em diretório de análise separado.
6. Fazer triagem estática: assinatura/magic bytes, cabeçalho, formatos reconhecidos, arquivos internos, estrutura de contêiner, possíveis partições e executáveis. Verificar formato antes de escolher a ferramenta. Não executar binários desconhecidos. Isolar extração, verificar caminhos e limitar recursos para evitar sobrescritas e expansão excessiva.
7. Investigar a tentativa anterior somente com logs ou erros disponíveis. Diferenciar falha de ferramenta, ambiente, formato desconhecido, compressão, criptografia e corrupção. Entropia elevada não comprova criptografia. Se a causa não for determinável, manter DESCONHECIDO.
8. Se houver executáveis reconhecíveis, identificar formato e arquitetura quando sustentados por evidência; selecionar candidatos relevantes para análise posterior. Não inventar partições, endereços ou drivers.
9. Produzir relatório de triagem (por exemplo, `projects/os/hardware/research/FIRMWARE_TRIAGE.md`, adaptado ao repositório) e atualizar inventário, fontes e backlog. Incluir ferramentas, comandos, logs pertinentes, artefatos, hashes, evidências, hipóteses e bloqueios.
10. Encerrar com uma tarefa seguinte específica e verificável por frente relevante. Não começar a implementar firmware, HMI completa, ECU flasher ou integração real com o veículo.

**Critérios de aceite:** inventário do ambiente e arquivo; hash se localizado; original inalterado; classificação do formato sustentada por evidência ou explicitamente desconhecida; resultados e falhas documentados; próximos passos; nenhuma escrita em módulos nem compra/instalação não autorizada.

A primeira triagem está registrada no [relatório de hardware](../projects/os/hardware/research/FIRMWARE_TRIAGE.md).

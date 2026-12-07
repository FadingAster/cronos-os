# Cronos Project — Engenharia Reversa e Personalização Automotiva

> Documento de referência para o proprietário e agentes de desenvolvimento (Codex). Versão revisada em 03/12/2026. Este documento é uma especificação inicial de pesquisa, não um relatório de testes ou garantia de compatibilidade.

## Estado atual — 03/12/2026

O Cronos Project tem três frentes independentes (ECU, BCM e OS), com CAN compartilhado. Este arquivo é o documento mestre do Cronos em Downloads. A estrutura de repositório da seção 5 fica como proposta para quando houver um repositório dedicado.

A triagem inicial de OS identificou um ZIP candidato com um pacote interno que declara a versão `00.62.00.23.00` e o formato `VUPFMT02`. O Windows registrou um host WeTransfer com nome de pós-venda Stellantis. A origem exata e a compatibilidade com o veículo seguem pendentes após consulta às referências públicas da Fiat. O [relatório de triagem](cronos-docs/FIRMWARE_TRIAGE.md) registra o inventário, o SHA-256, os testes de ferramentas e as limitações.

| Frente | Próxima tarefa verificável |
|---|---|
| OS / Hardware | Cruzar a versão instalada e, se necessário, o part number da Uconnect com a elegibilidade informada pela Fiat. |
| HMI / Core | Definir um sinal simulado para uma prova de conceito Flutter e Rust, caso a frente seja iniciada. |
| CAN | Reunir documentação da topologia e definir uma primeira simulação offline. |
| ECU | Identificar a central por etiqueta ou documentação da unidade. |
| BCM | Listar módulos e funções observáveis e vincular cada item à sua fonte. |
| Mobile | Selecionar o primeiro caso de consulta local e os campos necessários. |


## 1. Objetivo e princípios

Desenvolver uma plataforma própria de engenharia reversa, diagnóstico, personalização e gerenciamento automotivo, tendo como veículo inicial um Fiat Cronos 1.3 Firefly 2024 manual.

O projeto investiga a arquitetura eletrônica do veículo, ferramentas de comunicação e programação, funcionalidades de conforto e uma plataforma de infotainment que preserve, tanto quanto tecnicamente possível, a aparência e as funcionalidades originais da Uconnect. A substituição da capacidade de processamento da multimídia por hardware embarcado independente é a abordagem preferencial de pesquisa; não é uma solução já validada.

Princípios: modularidade, documentação viva, reaproveitamento de software e hardware existentes quando vantajoso, preferência por soluções abertas sem excluir ferramentas proprietárias necessárias, segurança, reversibilidade e desenvolvimento orientado por evidências.

Os três projetos principais (ECU, BCM e OS) têm backlogs independentes. Cronos CAN é infraestrutura compartilhada; retrofit é uma modalidade de implementação transversal. Não existe uma sequência global obrigatória entre os projetos. Dependências devem decorrer de necessidades técnicas reais.

## 2. Inventário do veículo

### 2.1. Informações reportadas pelo proprietário no documento original

- Fiat Cronos 2024, motor 1.3 Firefly, câmbio manual.
- Multimídia original Uconnect.
- Hill Holder, controle de tração e controle de estabilidade.
- Sensor de estacionamento traseiro.
- Setas integradas aos retrovisores.
- Sensor de luminosidade (finalidade ainda desconhecida).
- LED de posição e luz de rodagem diurna (DRL).
- Ar-condicionado manual.

Equipamentos reportados como ausentes: câmera de ré, faróis de neblina, piloto automático, modo Sport de fábrica e sensores de estacionamento dianteiros.

Esses dados são relatos registrados no documento de origem, não inspeções independentes. Confirmar os equipamentos quando necessário; ausência de um equipamento não implica ausência de suporte eletrônico. A situação de visão 360°, alerta de ponto cego, GNV e demais equipamentos não explicitamente confirmados deve ser registrada após verificação.

### 2.2. Identificação pendente

- Versão comercial, ano-modelo e códigos dos módulos.
- ECU: fabricante, família, part number, revisão de hardware, microcontrolador, software e calibração.
- BCM: fabricante, part number, revisão e firmware.
- Uconnect: fabricante, modelo, etiqueta, part number, revisão, processador, RAM, armazenamento e firmware.
- Topologia das redes, velocidades, protocolos, acesso por OBD e eventual Security Gateway (SGW).
- Configurações existentes e funcionalidades realmente suportadas.
- Identificação e procedência do pacote de atualização da multimídia já mencionado.

Magneti Marelli IAW 10GF e Continental Uconnect VP2 são referências de pesquisa, não identificações confirmadas desta unidade. Não presumir pinagens, firmware, mapas, endereços ou compatibilidade a partir desses nomes.

## 3. Organização do ecossistema

```text
Cronos Project
├── Cronos ECU                 Motor, firmware e calibração
├── Cronos BCM                 Carroceria, conforto e configuração
├── Cronos OS                  Infotainment e conectividade
│   ├── Cronos Hardware        Pesquisa e integração física da Uconnect
│   ├── Cronos HMI             Interface Flutter
│   ├── Cronos Core            Serviços próprios em Rust
│   └── Cronos Mobile          Aplicativo móvel
└── Cronos CAN                 Infraestrutura compartilhada
```

Cronos Hardware e Cronos Mobile são frentes de trabalho do OS, e não etapas obrigatórias para ECU ou BCM. Retrofits são atribuídos ao projeto responsável, com dependências cruzadas registradas. Cronos HMI e Cronos Core são nomes organizacionais propostos nesta revisão. O nome Cronos Studio é reservado para eventual ferramenta de pesquisa/diagnóstico no computador; seu escopo ainda não está definido.

### 3.1. Cronos CAN — infraestrutura compartilhada

- Identificar a topologia, módulos, interfaces, protocolos e limitações de acesso.
- Capturar mensagens passivamente, registrar sessões e correlacionar sinais com eventos observáveis.
- Criar ferramentas de análise semiautomatizada e assistência por IA, com validação humana e testes reproduzíveis.
- Desenvolver base DBC versionada, registrando origem, confiança, unidade, escala e evidências dos sinais.
- Documentar diagnóstico OBD-II e protocolos específicos quando identificados; desenvolver scanner próprio progressivamente.
- Separar captura bruta, decodificação, armazenamento, diagnóstico ativo e eventuais comandos autorizados.

Tecnologias candidatas: SocketCAN, Rust (`socketcan`, `can-dbc`), Python (`python-can`, `cantools`, `can-isotp`, `udsoncan`), SavvyCAN e ferramentas de análise. A compatibilidade com CAN clássico, CAN FD e outros barramentos depende do inventário.

CAN é o barramento; OBD-II é uma interface/ecossistema de diagnóstico padronizado; ISO-TP é transporte; UDS é um protocolo de diagnóstico; J2534 é uma interface de acesso padronizada. Nenhum deles implica por si só acesso integral ao firmware ou autorização para gravar. O acesso OBD pode não expor todas as redes.

### 3.2. Cronos ECU

Objetivos de pesquisa, sujeitos a viabilidade, segurança e autorização:

- Identificar hardware, firmware, calibração e método de leitura da ECU.
- Obter e preservar uma cópia verificável do firmware original da própria unidade, quando viável; distinguir leitura real, leitura virtual e pacote de atualização.
- Investigar interfaces USB-CAN, J2534 e programadores comerciais (por exemplo, KESS), sem presumir suporte.
- Investigar programação própria, backup e recuperação em bancada com ECU reserva.
- Analisar firmware com Ghidra, REA (identificação e disponibilidade a confirmar) e ferramentas complementares.
- Identificar funções e mapas de calibração; investigar editor próprio e comparação entre versões de firmware Fiat.
- Investigar modos Eco/Sport, MultiMap Switching e compatibilidade com piloto automático original, em colaboração com BCM.
- Avaliar interesse em Pops & Bangs apenas como tema de pesquisa de efeitos térmicos, mecânicos, emissões e legalidade; intensidade reduzida não garante segurança. Não é uma implementação aprovada.

Não assumir que um modo de condução é apenas um mapa, nem que o piloto automático depende exclusivamente da ECU. Não alterar proteções do motor, emissões ou mecanismos de segurança. Operações experimentais de escrita somente em bancada adequada após aprovação e plano de recuperação.

### 3.3. Cronos BCM

Objetivos de pesquisa e retrofit:

- Identificar o BCM, sua configuração e comunicação com os demais módulos.
- Investigar PROXI e alinhamento de módulos; não tratar alinhamento como desbloqueador universal.
- Investigar configurações de iluminação pela multimídia, LED de posição, DRL, faróis automáticos, Follow Me Home, iluminação de boas-vindas, faróis de neblina e Cornering Lights.
- Investigar retrovisores elétricos, Tilt Down, rebatimento automático, retrovisor eletrocrômico, abertura/fechamento dos vidros e sensor de chuva.
- Investigar Keyless Entry e partida por botão em longo prazo, preservando imobilizador, autenticação e proteções de partida.
- Partida remota: manter como item pendente de confirmação de interesse (a revisão anterior apontou uma possível divergência com o chat excluído). Em veículo manual, não implementar sem arquitetura de segurança independente e validação profissional; não contornar intertravamentos.
- Investigar piloto automático original em conjunto com ECU, incluindo comandos, chicote e intertravamentos.

Cada retrofit pode exigir configuração, firmware, sensores, atuadores, chicotes, estágio de potência e compatibilidade de módulos. A comunicação com o veículo não deve ser exposta diretamente à interface ou a clientes remotos. Iluminação e funções de condução ficam condicionadas à homologação e segurança aplicáveis.

### 3.4. Cronos OS — plataforma de infotainment

Objetivo: desenvolver uma plataforma própria de infotainment e gerenciamento, utilizando Linux como base e reaproveitando projetos existentes. Não desenvolver um kernel do zero. A expressão Cronos OS identifica a plataforma integrada, não um sistema operacional independente criado do zero.

#### 3.4.1. Cronos Hardware

Investigar física e logicamente a Uconnect antes de decidir a estratégia de integração. Inventariar:

- LCD, touchscreen, interface/controladora de vídeo e backlight.
- Amplificador, receptor FM, microfone, antenas, USB e interfaces de áudio.
- Circuitos de alimentação, transceiver CAN, conectores e chicotes.
- Carcaça, moldura, dissipadores, dimensões e espaço disponível.

Analisar o pacote de atualização e, quando disponível, o firmware original para investigar arquitetura, drivers, inicialização do LCD, touch, brilho, áudio, energia, CAN, comandos do volante, configurações, câmera e sensores de estacionamento. Não presumir que um pacote de atualização contém o dump completo ou todos os drivers. Não confundir firmware de referência com código licenciado para redistribuição.

Arquiteturas candidatas:

1. Substituição da placa de processamento por hardware próprio, reaproveitando componentes originais compatíveis.
2. Solução híbrida, conservando circuitos originais quando houver interfaces documentadas ou verificadas.
3. Reaproveitamento da plataforma original, caso sua capacidade e interfaces permitam; alternativa de pesquisa, não obrigação.

Raspberry Pi 4, 5 ou Compute Module são candidatos, não compras aprovadas. Avaliar também outras placas se necessário. Verificar interfaces de tela e touch, áudio, alimentação automotiva, transientes, desligamento, consumo em repouso, temperatura, vibração, tempo de boot, integração mecânica e recuperação. Preferir testes em bancada e alterações reversíveis. AI Box não é a abordagem preferencial registrada no documento original.

#### 3.4.2. Cronos HMI — interface Flutter

Decisão de linguagem: Flutter/Dart para a interface gráfica própria. A interface deve ser separada dos serviços nativos e das operações críticas. Desenvolver inicialmente com dados simulados. Priorizar preservação da aparência original e dos comandos físicos.

Funcionalidades pretendidas (viabilidade e prioridade avaliadas individualmente):

- Rádio FM, áudio, Bluetooth, chamadas e navegação GPS.
- Android Auto e Apple CarPlay, se existir integração técnica e juridicamente viável; não confundir Android Automotive OS com Android Auto. Autenticação, licenças, protocolos e componentes externos são dependências específicas.
- Comandos do volante, telemetria em tempo real, painel auxiliar, consumo, autonomia, histórico de viagens e diagnóstico.
- Monitoramento GNV, caso exista instalação e fonte de dados compatível.
- Configurações de iluminação e conforto integradas ao BCM por serviços validados.
- Câmera de ré, linhas dinâmicas (dependentes de sinais e calibração), sensores de estacionamento e expansão dianteira.
- Seleção de modos de condução somente se suportada e validada pela ECU.
- Integração futura com climatização digital, quando tecnicamente viável.

A ausência de um recurso pronto não autoriza criar uma implementação fictícia. Dados simulados devem estar explicitamente identificados e isolados do veículo real.

#### 3.4.3. Cronos Core — serviços Rust

Decisão de linguagem: Rust para os serviços próprios de produção. Preservar bibliotecas maduras em C/C++ e utilizar Python para engenharia reversa, automação e protótipos quando apropriado. Rust oferece garantias de segurança de memória e concorrência no código seguro, mas não garante menor latência, consumo ou segurança funcional; FFI, `unsafe`, hardware e lógica continuam exigindo validação.

Responsabilidades: acesso CAN, aquisição e normalização de sinais, telemetria, diagnóstico, armazenamento, APIs, integração com serviços do sistema, energia e gerenciamento de falhas. Não reimplementar BlueZ, PipeWire ou outros serviços maduros sem justificativa.

Separar processos onde a disponibilidade for importante. Utilizar IPC para serviços (gRPC, D-Bus ou sockets Unix, conforme necessidade) e FFI/Flutter Rust Bridge para bibliotecas locais quando fizer sentido. FFI não fornece isolamento contra falhas nativas; chamadas bloqueantes não devem travar a HMI. O mecanismo de comunicação definitivo será decidido por serviço, após protótipo.

#### 3.4.4. Plataforma Linux e embedder Flutter

**AGL (Automotive Grade Linux)** é a plataforma preferencial para avaliação; não é uma decisão irreversível. Investigar a distribuição de referência, Yocto, compositor Wayland, gerenciamento de aplicações e serviços, integrações de áudio, Bluetooth, navegação, rádio, câmera e demonstrações HMI. A disponibilidade desses componentes varia por versão, perfil de imagem, dependências e hardware. Aplicações de demonstração não equivalem a recursos prontos para o Cronos.

Alternativas de base: Linux convencional para prototipagem e, se necessário, distribuição própria construída com Yocto ou Buildroot. A decisão deve considerar suporte ao hardware, compatibilidade, tempo de boot, RAM, CPU/GPU, segurança, atualizações e manutenção.

**Toyota Connected IVI Homescreen** é o primeiro embedder a avaliar, dada sua orientação a infotainment e integração existente no ecossistema AGL/meta-flutter. Um embedder conecta o Flutter Engine à plataforma gráfica, entrada e recursos nativos; não é a HMI nem o back-end. Reaproveitar código existente sem reescrever em Rust apenas por uniformidade. Investigar integração com Wayland, DRM/KMS, EGL/Vulkan, vídeo, câmeras e múltiplas telas conforme a versão selecionada.

Alternativas:

| Embedder | Uso candidato |
|---|---|
| Toyota IVI Homescreen / variante flutter-auto | Primeiro candidato com AGL; confirmar relação entre variantes, receitas e versões |
| Sony Flutter Embedded Linux | Alternativa embarcada com Wayland/DRM |
| Flutter-Pi | Alternativa minimalista, especialmente para renderização direta DRM/KMS |
| Flutter Linux oficial (GTK) | Prototipagem no desktop; possível referência comparativa |

Investigar `meta-flutter` como camada de integração Yocto, sem assumir que todas as receitas são compatíveis com qualquer release. Comparar a mesma aplicação e funcionalidades equivalentes no mesmo hardware. Critérios: boot a partir da energização, RAM, CPU/GPU, frames e latência de entrada, vídeo/câmera, plugins, FFI, estabilidade, recuperação e manutenção. Não existem benchmarks próprios ainda. Manter a HMI e o Core desacoplados de APIs específicas do embedder sempre que possível.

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

#### 3.4.6. Cronos Mobile

Aplicativo próprio em Flutter, compartilhando modelos, componentes e lógica adequada com a HMI sem exigir o mesmo layout. Objetivos: consulta de telemetria, consumo, GNV quando disponível, viagens, custos operacionais, diagnósticos, localização do veículo e última posição de estacionamento, alertas de manutenção, bateria, configurações compatíveis de conforto e eventual conectividade remota. Recursos não confirmados individualmente permanecem no backlog de avaliação. A conectividade remota exige autenticação, autorização, proteção de dados, política de retenção e isolamento dos comandos automotivos.

## 4. Retrofits e limites de escopo

O inventário de possibilidades do documento original será preservado; presença na tabela não implica aprovação de compra ou implementação.

| Projeto responsável | Possibilidades |
|---|---|
| OS | Câmera de ré, sensores dianteiros (com BCM quando necessário), visão 360°, painel digital (projeto de alta complexidade) |
| BCM | Retrovisores elétricos, Tilt Down, rebatimento, eletrocrômico, neblina, sensor de chuva, Keyless Entry, partida por botão, ventilação traseira, climatização digital (com OS) |
| ECU + BCM | Piloto automático compatível, modos de condução e respectivas interfaces |

Veículos de referência, sem garantia de equivalência: Cronos Drive Plus, Cronos Precision, Fiat Argo, Fiat Pulse 1.3 manual, Fiat Fastback Impetus e Fastback Abarth. Confirmar existência das versões, ano-modelo, códigos de peças, chicotes, arquitetura e homologação antes de qualquer compra.

Itens originalmente registrados como não prioritários: iluminação ambiente RGB, carregador por indução, bancos elétricos e alerta de ponto cego. Manter como não prioritários até confirmação do proprietário. Sistemas artesanais de frenagem automática ficam fora do escopo de implementação. Partida remota não deve ser classificada como descartada sem reconfirmação (ver BCM).

Visão 360°, ventilação traseira, painel digital, retrovisor eletrocrômico, climatização digital, alertas de manutenção e monitoramento remoto de bateria são ideias preservadas, não requisitos de entrega confirmados. O agente não deve promover sugestões a requisitos por conta própria.

## 5. Arquitetura do repositório (proposta, não estrutura obrigatória)

```text
cronos-project/
├── README.md
├── AGENTS.md
├── CHANGELOG.md
├── docs/
│   ├── PROJECT.md
│   ├── VEHICLE.md
│   ├── REQUIREMENTS.md
│   ├── ARCHITECTURE.md
│   ├── DECISIONS.md
│   ├── RESEARCH.md
│   ├── EQUIPMENT.md
│   ├── SAFETY.md
│   └── SOURCES.md
├── projects/
│   ├── ecu/                  # documentação, backlog e código quando necessário
│   ├── bcm/
│   └── os/
│       ├── hardware/
│       ├── hmi/
│       ├── core/
│       └── mobile/
├── shared/
│   ├── can/
│   │   ├── dbc/
│   │   └── captures/
│   └── contracts/           # modelos e interfaces compartilhados
├── firmware/
│   ├── original/            # cópias locais imutáveis, não publicar
│   ├── extracted/
│   ├── analysis/
│   └── metadata/
├── tools/
├── tests/
└── experiments/
```

Adaptar ao repositório existente antes de criar ou mover arquivos. Não sobrescrever documentação, alterar projetos de terceiros, iniciar subprojetos fictícios ou criar diretórios vazios apenas para reproduzir esta árvore. Criar backlog e documentação por projeto quando houver conteúdo. Registrar decisões e mudanças em Git. Ignorar firmwares proprietários, logs com dados pessoais, credenciais e artefatos volumosos no controle de versão; manter metadados, hashes e referências permitidas. Não publicar firmware ou dados sensíveis.

## 6. Metodologia e regras permanentes para AGENTS.md

Registrar cada descoberta: identificador, data, componente, afirmação, fonte (URL ou arquivo e hash), evidência, método reproduzível, ambiente, resultado, limitações, dependências e próxima ação. Separar observação de interpretação. Indicar explicitamente o escopo (modelo, versão, unidade ou ambiente testado).

Usar três atributos independentes:

| Evidência | Estado de trabalho | Decisão de escopo |
|---|---|---|
| DESCONHECIDO | NÃO INICIADO | NÃO AVALIADO |
| HIPÓTESE | EM PESQUISA | SUGERIDO |
| PROVÁVEL | EM TESTE | APROVADO |
| CONFIRMADO | BLOQUEADO | OPCIONAL |
| REFUTADO | VALIDADO / CONCLUÍDO | NÃO PRIORITÁRIO / DESCARTADO |

Um resultado pode estar confirmado para uma placa de referência, mas não para a Uconnect deste veículo. Um objetivo aprovado pode continuar sendo uma hipótese quanto à viabilidade. A tabela não associa automaticamente os estados de cada coluna.

Regras para o agente:

1. Não inventar pinagens, endereços CAN, mapas, identificadores, resultados, fontes, arquivos, versões ou explicações para falhas. Não promover hipótese a fato sem evidência.
2. Distinguir relato do proprietário, documentação oficial, código-fonte, teste reproduzível, fonte de terceiros e inferência. Não confundir compilação bem-sucedida com funcionamento em hardware real.
3. Não transformar sugestões em requisitos, eliminar funcionalidades ou fechar decisões de arquitetura sem autorização. Registrar alternativas e motivos em DECISIONS.md.
4. Inspecionar o ambiente e o repositório antes de modificar. Preservar histórico, fontes e arquivos originais; documentar mudanças reais e não simular resultados.
5. Não instalar ferramentas, comprar equipamentos, enviar dados a terceiros, executar binários desconhecidos, alterar firmware ou atuar sobre o veículo sem autorização adequada. Usar ambiente de análise isolado.
6. Nunca assumir compatibilidade por semelhança de nome, veículo, conector ou família de ECU.
7. Não colocar os três projetos em uma sequência obrigatória. Documentar dependências reais e manter backlogs separados.
8. Antes de encerrar uma sessão, relatar arquivos realmente alterados, comandos/testes executados, resultados observados, bloqueios e próxima tarefa concreta. Se não foi testado, declarar isso.
9. Respeitar licenças, propriedade intelectual, privacidade e segurança. Verificar licença e versão de cada dependência reutilizada; não presumir que código aberto implica ausência de obrigações.
10. Priorizar o menor experimento capaz de responder a uma pergunta técnica; evitar implementação especulativa da aplicação completa.

## 7. Ferramentas e equipamentos

Ferramentas de pesquisa candidatas ou previamente mencionadas: Ghidra, REA, Codex, Python, ImHex, Binwalk, 7-Zip, WSL/Linux, SavvyCAN, KiCad e Git. Verificar instalação, versão, arquitetura, caminho e teste de funcionamento; não marcar como disponíveis sem inspeção. Histórico de problemas com Java/JDK e REA/Ghidra é uma pista de pesquisa, não explicação comprovada para a falha do pacote Uconnect.

Equipamentos para avaliação posterior: USB-CAN com isolamento galvânico e suporte adequado à rede, OBD2 Breakout Box, multímetro, analisador lógico, osciloscópio, fonte de bancada com proteção e limitação de corrente, multimídia usada de estudo, ECU reserva, Raspberry Pi/Compute Module. Não comprar antes de identificar a necessidade e compatibilidade. Não energizar módulos sem identificar alimentação, terra e interfaces.

## 8. Segurança, confiabilidade e privacidade

- Preservar comandos físicos, imobilizador, proteções de partida, motor, emissões e iluminação; não interferir em ABS, ESC, airbags, Hill Holder e controle de tração.
- Manter funções essenciais independentes da HMI. Falha ou reinício da multimídia não deve afetar a condução nem transmitir comandos indevidos.
- Iniciar comunicação CAN em modo passivo/listen-only real, quando disponível e verificado. Não confundir leitura diagnóstica ativa com escuta passiva; não enviar comandos durante o primeiro inventário.
- Trabalhar com firmware original intacto e hashes; manter cópias e resultados de extração separados. Validar recuperação em bancada antes de qualquer escrita.
- Sem firmware experimental, comandos de atuação ou calibrações no veículo de uso diário sem avaliação, testes e autorização explícita. Não contornar controles de acesso ou intertravamentos de segurança.
- Planejar alimentação automotiva protegida, desligamento seguro, watchdog, recuperação, atualização reversível e proteção contra descarga da bateria.
- Proteger credenciais, localização, histórico de viagens e dados pessoais. Não expor serviços CAN/diagnóstico diretamente à internet; estabelecer permissões e autenticação.
- Avaliar conformidade legal, emissões, homologação, segurança elétrica e impacto sobre garantia/seguro antes de instalar modificações. Obter validação especializada quando necessário.

## 9. Backlogs independentes e próximos marcos

Os marcos abaixo são propostas iniciais, não prazos nem fases globais.

| Frente | Primeiro marco verificável | Próximos marcos condicionais |
|---|---|---|
| Hardware / OS | Inventário e análise offline do pacote Uconnect | Identificação de hardware; prova de reaproveitamento em bancada; escolha da placa e integração |
| HMI / Core | Prova de conceito Flutter + serviço Rust com dados simulados | Testar AGL/embedders, APIs, KUKSA opcional, áudio e demais integrações |
| CAN | Inventário da topologia e requisitos de interface; simulação offline | Captura passiva autorizada, DBC validado e diagnóstico próprio |
| ECU | Identificação exata da central e pesquisa de métodos de leitura | Backup verificável; bancada; análise de firmware; estudo de calibração |
| BCM | Inventário de módulos, funções e documentação | Análise de configurações; testes em bancada; retrofits compatíveis |
| Mobile | Definição dos casos de uso e contrato de dados | Consulta local; histórico; eventual conexão remota segura |

A prioridade imediata é recuperar a pesquisa offline do pacote já baixado, pois pode produzir evidência sobre a multimídia sem compra de equipamentos. Uma prova de conceito independente de software pode ocorrer em paralelo, mas não é parte obrigatória da primeira tarefa do Codex.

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

## 11. Referências técnicas iniciais

Links para investigação, não evidência de compatibilidade com o Cronos. Confirmar documentação, release, licença e commit utilizado no momento da adoção.

| Projeto | Referência |
|---|---|
| Automotive Grade Linux | https://docs.automotivelinux.org/ |
| Toyota Connected IVI Homescreen | https://github.com/toyota-connected/ivi-homescreen |
| Meta Flutter (Yocto) | https://github.com/meta-flutter/meta-flutter |
| Sony Flutter Embedded Linux | https://github.com/sony/flutter-embedded-linux |
| Flutter-Pi | https://github.com/ardera/flutter-pi |
| Flutter Linux | https://docs.flutter.dev/platform-integration/linux/building |
| Dart FFI | https://dart.dev/interop/c-interop |
| Flutter Rust Bridge | https://github.com/fzyzcjy/flutter_rust_bridge |
| Embedded Rust Book | https://doc.rust-lang.org/embedded-book/ |
| Eclipse KUKSA Databroker | https://github.com/eclipse-kuksa/kuksa-databroker |
| KUKSA CAN Provider | https://github.com/eclipse-kuksa/kuksa-can-provider |
| COVESA VSS | https://github.com/COVESA/vehicle_signal_specification |
| SocketCAN | https://docs.kernel.org/networking/can.html |
| Yocto | https://docs.yoctoproject.org/ |
| Buildroot | https://buildroot.org/ |

## 12. Registro das decisões e limitações desta revisão

- Preferência definida na conversa: Flutter/Dart para HMI e Rust para serviços próprios, sem exigir reescrita de dependências maduras.
- AGL e Toyota IVI são primeiros candidatos de avaliação; Sony eLinux e Flutter-Pi são alternativas. KUKSA e VSS permanecem candidatos. Nenhum foi testado no hardware do Cronos.
- A divisão em três projetos, a árvore do repositório, a nomenclatura HMI/Core e a ordem da primeira tarefa são propostas organizacionais para evitar dependências artificiais. Podem ser adaptadas ao repositório e às decisões do proprietário.
- O documento original foi usado como base; o chat excluído não está integralmente disponível. Não é possível validar todas as preferências atribuídas ao proprietário. Preservar ideias e reconfirmar prioridades antes de implementar; partida remota exige confirmação expressa de interesse e viabilidade.
- Não foi inspecionado o pacote Uconnect, nem o veículo, nem o computador de desenvolvimento nesta revisão. Nenhum resultado de análise, benchmark, identificação física ou compatibilidade é alegado.

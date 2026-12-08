# Histórico das decisões

## Decisões de 07/12/2026 — vigentes na branch de revisão

- **APROVADO / implementação pendente:** AGL/Yocto, Qt Quick/QML/Qt Quick 3D substituem Flutter na HMI embarcada; Rust monolítico modular separado, IPC D-Bus (Qt D-Bus/C++ mínimo e zbus); sem CXX-Qt inicialmente. Uconnect completa retirada e guardada, sem reaproveitamento obrigatório; preservação da eletrônica e comandos originais. Flutter Mobile permanece candidato. Ver [arquitetura](ARCHITECTURE.md).
- **APROVADO / planejamento em andamento:** interfaces e funcionalidades primeiro, prototipagem com simulação depois, contratos e Core progressivos conforme necessidade. Ver [roadmap vigente](ROADMAP.md). Evidências anteriores de AGL/Flutter/uptime preservadas.
- **APROVADO / validação pendente:** MapLibre para renderização cartográfica; fontes, rotas e tráfego não definidos. Valhalla/OSM candidatos.
- **APROVADO / planejamento:** Orbital Soft, tema Orbital Violet; Home com posições fixas e cinco widgets personalizáveis. Autonomia C, temperaturas A, sistema elétrico C, consumo B, viagem B, miniplayer A modificado com arte circular, mapa B, plataforma A, barra superior A, barra inferior A. Especificação, restrições, pendências e referência recuperada em [DESIGN.md](../projects/os/hmi/DESIGN.md).
- **APROVADO / conceito:** Parking Assist, narrativa carro/serpente/plataforma; manter detalhes pendentes como pendentes. Não promover protótipos visuais a implementação, nem afirmar resultados de testes não realizados.

## Decisões de 08/12/2026: mestre 3D oficial e ensaio no Qt Quick 3D

- **Mestre do Cronos (APROVADO):** o proprietário declarou o mestre v5 revisão 38 o modelo oficial do Cronos 2024 para o Cronos OS até a próxima atualização. Arquivos, fora do Git:
  - `tools/blender/cronos-v5-lisura-lateral/revisao/cronos-2024.blend`, SHA-256 `5b3e1327…`;
  - `cronos-2024-agl.glb`, SHA-256 `e49019bc…`.

  O registro completo está no `DECISIONS.md` da cópia local da `main`, ainda não commitado. A promoção para `projects/os/hmi/assets/cronos-2024/` cabe ao Codex.
- **Próximo passo do Cronos OS (APROVADO):** o proprietário escolheu ensaiar o mestre r38 no Qt Quick 3D. As alternativas apresentadas eram:
  - o ensaio, que foi o recomendado;
  - o marco 0.1 (Core zbus e Home Qt com uptime);
  - continuar o planejamento das telas.

  A escolha autorizou instalar no WSL o Qt 6.4.2 e o CMake pelo apt. O resultado está em [OS-HMI-Q3D-01](../projects/os/hmi/ensaios/quick3d-mestre/README.md). A ordem de planejamento do roadmap não mudou.
- **Pendente: tratamento da cor no caminho GLB → QML (NÃO DECIDIDA).** O balsam do Qt 6.4.2 grava em hex as cores lineares do glTF, e o Qt as lê como sRGB. Com isso, todos os materiais escurecem. Alternativas:
  - (a) converter no gerador (`--corrigir-cor`);
  - (b) verificar primeiro o balsam do Qt 6.12 do AGL e só corrigir se o erro continuar;
  - (c) ajustar as cores à mão nos materiais da HMI.

  Recomendação: (b), usando (a) nos protótipos até lá.

O restante deste documento é histórico. Decisões conflitantes de Flutter na HMI e reaproveitamento Uconnect foram superadas; testes e fontes continuam válidos no escopo original.

## 12. Registro das decisões e limitações desta revisão

- Preferência definida na conversa: Flutter/Dart para HMI e Rust para serviços próprios, sem exigir reescrita de dependências maduras.
- AGL e Toyota IVI são primeiros candidatos de avaliação; Sony eLinux e Flutter-Pi são alternativas. KUKSA e VSS permanecem candidatos. Nenhum foi testado no hardware do Cronos.
- A divisão em três projetos, a árvore do repositório, a nomenclatura HMI/Core e a ordem da primeira tarefa são propostas organizacionais para evitar dependências artificiais. Podem ser adaptadas ao repositório e às decisões do proprietário.
- O documento original foi usado como base; o chat excluído não está integralmente disponível. Não é possível validar todas as preferências atribuídas ao proprietário. Preservar ideias e reconfirmar prioridades antes de implementar; partida remota exige confirmação expressa de interesse e viabilidade.
- Não foi inspecionado o pacote Uconnect, nem o veículo, nem o computador de desenvolvimento nesta revisão. Nenhum resultado de análise, benchmark, identificação física ou compatibilidade é alegado.

## Organização em 03/12/2026

O Markdown original foi dividido por assunto e por frente. A árvore abaixo registra a proposta anterior. A estrutura atual está no índice do [README](../README.md).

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

## Próxima investigação da Uconnect — 03/12/2026

O projeto passa a priorizar a descoberta de comportamentos para implementação própria. A triagem de compatibilidade como atualização permanece no histórico. O fluxo dos sensores traseiros é a primeira proposta de protótipo com dados simulados. A identificação das interfaces físicas segue pertinente ao reaproveitamento de componentes originais.

## Revisão da prioridade dos sensores traseiros

O proprietário descartou o protótipo de visualização dos sensores traseiros com dados simulados como marco do roadmap. O sistema original já funciona e fornece a referência observável. Se a integração futura exigir identificar os sinais do veículo, considerar captura passiva da rede em conjunto com a observação da central. A proposta anterior permanece neste histórico.

## Prioridade de arquitetura do Cronos OS — 03/12/2026

O proprietário orientou priorizar o sistema operacional e a arquitetura do ecossistema. Definir fronteiras entre fontes e adaptadores, Core, HMI, Mobile e infraestrutura CAN. A seleção de placa, tela e eventuais conversores fica vinculada aos requisitos de integração. AGL, KUKSA/VSS e os mecanismos de comunicação seguem como opções de avaliação. O primeiro marco é um contrato de leitura, com origem e validade do dado. Esta decisão ajusta a ordem da investigação sem alterar o escopo de ECU, BCM ou retrofits.

## Planejamento da avaliação do AGL em 05/12/2026

O proprietário pediu o planejamento para decidir como iniciar e lembrou que a demo já havia rodado no navegador. O [registro da VM de 03/12/2026](../tools/agl-demo/README.md) confirma o boot do AGL Vimba 22.0.1 e o acesso ao QEMU pelo Brave via noVNC. O [plano do Cronos OS](../projects/os/README.md#plano-para-avaliar-o-agl) parte dessa VM. A escolha do AGL como base final e do ambiente de compilação segue em avaliação.

- **Demo Flutter em VM** · reaproveitar o ambiente existente. O teste de navegação a partir da tela de boas-vindas é opcional.
- **Imagem própria com Yocto desde o início** · permite verificar empacotamento e controle de versões. Depende de um ambiente Linux com espaço adequado e faz mais sentido quando houver uma configuração ou um componente próprio para empacotar.
- **Protótipo Flutter em Linux convencional** · permite desenvolver a HMI e o contrato com o Core enquanto o ambiente AGL é avaliado. A integração gráfica com o AGL será avaliada na VM.

## Proposta para a primeira imagem do Cronos OS em 05/12/2026

A primeira imagem de desenvolvimento proposta inclui uma tela Flutter de estado do sistema e um serviço Rust de leitura local. A leitura do tempo de atividade da VM permite verificar a integração sem depender de uma fonte veicular. A proposta é começar com o aplicativo no lançador existente do AGL. Uma tela inicial própria iniciada no boot exige validar também a integração com o compositor e fica como opção para um marco posterior. [Escopo e critérios de aceite](../projects/os/README.md#primeira-imagem-de-desenvolvimento-proposta)

Para o protótipo, um socket Unix permite trocar dados entre os processos locais sem configurar rede IP. D-Bus segue como alternativa para serviços que precisem da integração de permissões e interfaces do barramento. A definição de uma API para o Mobile e a avaliação de KUKSA/VSS dependem dos casos de uso correspondentes.

A [seleção de componentes proposta](../projects/os/README.md#componentes-do-agl-recomendados-para-o-cronos) parte da base gráfica e dos serviços de sistema do AGL. Áudio com PipeWire e WirePlumber é a primeira integração de multimídia sugerida, seguida de Bluetooth com BlueZ. O perfil completo da demo serve de referência para verificar pacotes e comportamentos. As prioridades de integração seguem abertas à decisão do proprietário.

## Prioridade de implementação do Cronos OS em 05/12/2026

O proprietário priorizou criar e compilar os componentes próprios do Cronos OS. O teste de música por Bluetooth fica como opcional e será retomado quando houver um caso concreto de uso. O primeiro incremento é ler o tempo de atividade do Linux no Cronos Core para preparar a integração com a HMI. [Cronos Core](../projects/os/core/README.md)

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

  O registro completo está na seção [Modelo do Cronos 2024 em uso](#modelo-do-cronos-2024-em-uso-mestre-v5-revisão-38-oficial-para-o-cronos-os-com-o-v7-pausado-em-08122026), mais abaixo. A promoção para `projects/os/hmi/assets/cronos-2024/` cabe ao Codex.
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
- **Branch atualizada com o trabalho local da main (APROVADO):** o proprietário pediu para atualizar esta branch com a `main`. A `main` do GitHub não tinha commits novos. O trabalho do modelo 3D que estava sem commit na pasta da `main` deste PC entrou por um commit próprio, mesclado aqui. A `main` não foi alterada. Ficaram fora 12 imagens com pontos sobre fotos de terceiros (`medicao-v5/janelas-*.png`, `medicao-v5/perfil-v5-*.png`, `v6/ajuste-*.png`), como já faz `v7-blueprint/.gitignore`. Os links para elas nos READMEs desses experimentos não abrem no GitHub.
- **Início do software do Cronos OS (APROVADO):** o proprietário pediu para começar a parte de software e aprovou começar pelo marco 0.1 do [roadmap](ROADMAP.md): Core Rust/zbus que fornece o uptime por D-Bus e uma tela Qt de teste que o mostra. A tela não é a Home aprovada, porque o uptime não está entre os componentes da Home ([restrições](../projects/os/hmi/DESIGN.md#home--composição-aprovada)).
- **Home: interações, mídia e ambiente (APROVADO / planejamento).** Decididas na conversa com outro assistente e registradas no commit `af46849`. O texto completo está no [DESIGN.md](../projects/os/hmi/DESIGN.md#home--gêmeo-digital-ambiente-e-interações-decisões-de-0812):
  - personalização dos cinco espaços por toque prolongado, só com o veículo estacionado;
  - indicador central como arco único com quatro estados (repouso, funcionamento, atenção e falha crítica);
  - Modo Exploração quando não há rota;
  - disco do miniplayer: gira durante a reprodução e fica estático na pausa ou sem sessão. A serpente não forma mais o disco; ela fica reservada à inicialização;
  - ambiente contextual (Orbital Environment);
  - estados de carroceria e rodas e os gestos de portas, vidros e porta-malas;
  - aba Veículo para o detalhamento.

  Comandos reais dependem de capacidade física confirmada. Ficam pendentes:
  - as paletas Orbital Horizon e Sapphire (a última prévia não foi aprovada);
  - as propostas de toque simples e rotação manual;
  - Light Studio / Show Mode, que fica no backlog e depende de BCM + OS.

## Decisões de 09/12/2026: Door System no veículo virtual (OS-001 a OS-005)

- **Prioridade funcional por fatias verticais (APROVADO).** Registrada pelo proprietário no [roadmap](ROADMAP.md#prioridade-vigente--desenvolvimento-funcional-incremental-09122026), no commit `0edd330`. Ela substitui a prioridade de planejamento de interfaces de 07/12. A primeira tarefa autorizada vai do OS-001 ao OS-005.
- **Divisão do código em pastas (APROVADO / aplicado).** O proprietário pediu para dividir a implementação em pastas e verificar a arquitetura.
  - Core: `system.rs`, `vehicle.rs`, `adapters/` e `ipc/`.
  - Aplicação Qt: `ipc/`, `qml/` e `testes/`.

  A divisão segue a [organização interna proposta](ARCHITECTURE.md#organização-interna-proposta-criar-somente-conforme-necessidade). Nenhuma pasta foi criada vazia. Os módulos de clima, áudio, conectividade e os demais continuam sem pasta até haver caso concreto. As pastas de primeiro nível (`core`, `hmi`, `mobile`, `hardware`) não mudaram.
- **Contrato das portas (PROPOSTO, a revisar pelo proprietário).** O texto completo está no [Core](../projects/os/core/README.md#portas-e-travas-do-veículo-virtual). Escolhas feitas nesta sessão e suas alternativas:
  - **Trava informada por porta, comando para o veículo inteiro.** A granularidade física é desconhecida. Alternativa: comando por porta, que fica para quando a capacidade física for confirmada.
  - **Dois métodos explícitos, `Lock` e `Unlock`, que respondem depois da execução** (`confirmed` ou `rejected` com motivo). Alternativas: um método com argumento de ação, ou resposta imediata com confirmação só pelo sinal. A escolha evita alternância implícita e deixa o resultado na própria chamada.
  - **Notificação pelo sinal `Changed` com o estado completo, mais a leitura periódica na HMI.** A leitura detecta Core ausente ou travado, que um sinal sozinho não revela. Alternativa: propriedades D-Bus com `PropertiesChanged`.
  - **Comandos só no modo simulação:** o objeto `Doors1` só existe com `cronos-core --veiculo-virtual`. Alternativa: servir sempre o objeto, com tudo indisponível fora da simulação.
  - **Mudanças de teste por `org.cronos.Simulator1`**, servido só nesse modo. Também serve ao OS-006. Alternativa: arquivo de cenário na inicialização, que não permite mudanças durante o teste.
  - **Pendente:** prazo de validade no próprio comando. Hoje, um comando que expira na HMI ainda pode ser executado se o Core travado voltar. A tela não mostra sucesso nesse caso.
- **Veículo virtual segundo o manual e o relato do proprietário.** Base: [VEH-MAN-01 e VEH-OBS-01](VEHICLE.md#211-comportamento-documentado-no-manual-oficial-linha-2024). Detalhes no [Core](../projects/os/core/README.md#portas-e-travas-do-veículo-virtual).
  - **APROVADO pelo proprietário:**
    - travamento automático a 20 km/h como padrão;
    - opção "destravar só o motorista" criada e desligada por padrão, como no carro hoje.
  - **PROPOSTO nesta sessão:**
    - **A opção vale só para os botões da chave**, como diz o manual. `Unlock` do Cronos OS continua destravando as quatro, como o botão central do painel. Alternativa: fazer a tela seguir a mesma opção.
    - **O travamento automático acontece uma vez por passagem pelos 20 km/h** e não acontece com porta aberta. Alternativa: travar de novo enquanto o carro estiver acima de 20 km/h. O comportamento real do carro depois de destravar em movimento é **DESCONHECIDO**.
    - **Sem janela de tempo entre os dois toques da chave.** O tempo real é desconhecido e fica como `shortcut` no código.
    - **O valor de 20 km/h é fixo no código.** O carro não oferece ajuste desse valor no menu. Alternativa: tornar o valor ajustável no simulador.
- **Painel de desenvolvimento, OS-006 (PROPOSTO nesta sessão, a revisar pelo proprietário).** Detalhes na [aplicação Qt](../projects/os/hmi/app/README.md#os-hmi-03--09122026--painel-de-desenvolvimento-os-006).
  - **Executável separado, `cronos-painel-dev`,** em `hmi/app/dev/`. Assim a HMI do produto não carrega controles de teste. Alternativa: uma aba escondida dentro da própria HMI, que dispensa a segunda janela mas mistura teste e produto.
  - **`Simulator1.ReadState` mostra o estado real,** inclusive o que a fonte indisponível esconde. Assim, com a HMI ao lado, dá para ver a diferença entre o real e o lido. Alternativa: o painel ler o `Doors1` como a HMI, sem ver o estado guardado durante a falha.
  - **As falhas injetadas pelo painel são as que o simulador já tinha:** fonte indisponível e condição segura não confirmada. Core travado e encerrado continuam só nos testes automáticos. Alternativa: novos métodos de falha no `Simulator1`, como atraso de resposta, que ficam para quando houver um caso que precise deles.
  - ~~**Velocidades fixas** (0, 10, 19, 20, 30 e 60 km/h), sem controle deslizante, porque o Qt Quick Controls não está instalado. Instalar o módulo exige autorização.~~ **Substituída no mesmo dia.** O proprietário autorizou instalar "o que for preciso, como o Qt Quick Controls". Foram instalados `qml6-module-qtquick-controls` e `qml6-module-qtquick-templates` 6.4.2 no WSL, e o painel passou a usar os controles prontos, no estilo Material escuro. Os detalhes estão na [aplicação Qt](../projects/os/hmi/app/README.md#os-hmi-03--09122026--painel-de-desenvolvimento-os-006).
  - **A tela de testes da HMI (`PainelPortas.qml`) continua com os botões próprios.** A HMI do produto terá componentes próprios, conforme o DESIGN.md. Alternativa: trocar também por Qt Quick Controls, o que só serviria à tela provisória.
  - **O painel manda as alterações em fila, uma por vez.** O zbus 4.0.1 despacha cada chamada numa tarefa própria, então a ordem de chamadas seguidas não é garantida. Alternativa: garantir a ordem no próprio Core, o que mexe em todos os serviços e fica para quando um caso real precisar.

## Decisões de 09/12/2026: vidros e porta-malas (OS-007)

Detalhes no [Core](../projects/os/core/README.md#vidros-e-porta-malas-do-veículo-virtual) e na [aplicação Qt](../projects/os/hmi/app/README.md#os-hmi-04--09122026--vidros-e-porta-malas-os-007). O relato que embasa as decisões está no [VEH-OBS-02](VEHICLE.md#232-vidros-relato-de-09122026).

- **Próximo item: OS-007 (APROVADO).** Foi recomendado entre OS-007, OS-008 e OS-009 por três motivos:
  - é a continuação direta das portas;
  - o manual já descreve vidros e porta-malas;
  - o proprietário já tinha confirmado os vidros traseiros elétricos.

  O proprietário respondeu às três perguntas da proposta, o que valeu como escolha. A falha parcial do travamento fica em aberto sem bloquear o OS-007.
- **Posição do vidro opcional (APROVADO pelo proprietário).** Nas palavras dele: "mantém a opção meio que em aberto". Se o carro informar a posição, a tela mostra o vidro abrindo e fechando; se não, só os botões de abrir e fechar, "mesmo controle". Aplicado assim:
  - o vidro sem posição vem `unavailable`;
  - os comandos não dependem da posição.
- **Respostas e estados dos vidros (PROPOSTO nesta sessão):**
  - **Resposta `sent` quando o carro não informa a posição.** Alternativas descartadas:
    - responder `confirmed`, que no carro real seria sucesso falso;
    - recusar o comando, o que contraria a decisão acima.
  - **Vidro `open` é qualquer posição que não seja fechado.** Alternativa: porcentagem, que depende de um sinal que talvez não exista.
- **Comando dos vidros pela tela (APROVADO pelo proprietário).** A proposta era deixar a tela só com a leitura e o comando no painel de desenvolvimento, por risco de prender a mão. O proprietário recusou: "o vidro tem limitação para isso", o antiesmagamento. A proposta fica registrada aqui como histórico. Ainda falta verificar se o antiesmagamento age quando o pedido chega pela rede.
- **Porta-malas: só abrir, com um pedido ao BCM (APROVADO pelo proprietário).** Nas palavras dele: "a gente pode só enviar para o body control module para abrir". A mensagem terminou com um "Não." solto. A interpretação adotada é que os dois toques da chave ficam de fora. Corrigir se for outra a intenção.
- **Implementação (PROPOSTO nesta sessão, a revisar pelo proprietário):**
  - **Interface nova `org.cronos.Body1`,** com `Open(id)` e `Close(id)` para vidros e porta-malas. Alternativas:
    - ampliar o `Doors1`, o que mudaria o contrato das portas;
    - criar `Windows1` e `Trunk1`, o que exigiria dois clientes na HMI.
  - **A fonte de leitura do veículo (`SetAvailable`) vale para portas, vidros e porta-malas.** Alternativa: uma fonte por interface.
  - **Chave em MAR ou STOP no simulador,** com os vidros recusados em STOP (`ignition_off`). Ficam de fora o minuto depois do STOP e o bloqueio dos vidros traseiros.
  - **Porta-malas recusado com qualquer velocidade acima de 0.** O limiar real é desconhecido.
  - **Antiesmagamento simulado com um obstáculo por vidro:** a resposta é `pinch_protection`, ou `sent` sem a posição.
  - **`ReadState` ampliado com três argumentos no fim,** em vez de um segundo método. O único cliente é o painel de desenvolvimento.
  - **`CarroceriaClient` copia o ciclo de conexão do `PortasClient`** (comentário `shortcut`). Uma base comum entra no terceiro cliente.
  - **O botão das telas de teste virou `Botao.qml`,** compartilhado pelos dois painéis.

O restante deste documento é histórico, exceto as seções do modelo 3D e dos plugins de agente de 07 e 08/12/2026, trazidas da `main` local, que seguem vigentes. Decisões conflitantes de Flutter na HMI e reaproveitamento Uconnect foram superadas; testes e fontes continuam válidos no escopo original.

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

## Reconstrução do modelo 3D do Cronos em 07/12/2026

- **Decisão do proprietário:** refazer todo o modelo 3D do Cronos 2024, porque a versão atual não tem o nível de detalhe exigido para o modelo mestre do projeto. A versão procedural fica arquivada só como documentação em `tools/blender/cronos-v5-procedural-final`, uma pasta local fora do Git, com script, `.blend`, GLB, renders, logs e hashes.
- **Diagnóstico que motivou a decisão:** closes feitos pelo MCP do Blender mostraram que o problema está na forma de construção, não na falta de peças. A carroceria é amostrada a partir de funções, e as superfícies ajustadas por Delaunay deixam ondulações nas portas. As fronteiras dos vidros ficam serrilhadas, com rasgos brancos no teto e na coluna B. Retrovisores e maçanetas são elipsoides, e as juntas são linhas desenhadas sobre a superfície. [Registro da revisão OS-HMI-3D-09](../projects/os/hmi/assets/cronos-2024/README.md#os-hmi-3d-09--07122026--acervo-por-ângulo-colunas-e-vidros)
- **Alternativas apresentadas:**
  - Remodelar a carroceria em quads com subdivisão. Foi a recomendação e foi aprovada.
  - Corrigir o modelo atual, o que seria rápido mas manteria a aparência procedural.
  - Avaliar um modelo comercial com licença para uso embarcado. Nada seria comprado sem aprovação.
- **Restrições mantidas:**
  - Cotas da ficha do Drive 1.3 MT.
  - Unidades em metros, frente em +Y e piso em Z = 0.
  - Raiz `Cronos_2024`, pivôs das rodas no centro dos cubos e exportação para GLB da HMI.
  - Conferência com o [acervo por ângulo](../projects/os/hmi/assets/cronos-2024/REFERENCIAS.md).
  - Geração reproduzível por script. A validação será adaptada à nova estrutura, mantendo as verificações de cotas.

## Volta à v5 como base do modelo 3D em 07/12/2026

- **Decisão do proprietário:** seguir o plano recomendado. A v5 procedural volta a ser a base do modelo. A medição por câmera reconstruída, criada na v6, passa a corrigir a v5. A decisão de reconstrução acima fica preservada como histórico.
- **Motivo:** no teste OS-HMI-3D-13, a carroceria da v6 ficou pior que a da v5 no mesmo ângulo e com a mesma luz. A causa está na construção: a malha única suavizada da v6 apaga ombro, cintura e a base dos vidros, que a v5 escreve nas fórmulas das superfícies.
- **Alternativas consideradas:**
  - Continuar a v6 pelos critérios de aceitação 1 a 4. O critério 1 seria usado como teste antes das etapas seguintes.
  - Corrigir a v5 por medição e depois detalhá-la. Foi a recomendação e foi aprovada.
- **Custo aceito:** a v5 é composta de muitas peças, e não de uma malha única de carroceria.
- **Registro:** [OS-HMI-3D-14](../projects/os/hmi/assets/cronos-2024/README.md#os-hmi-3d-14--07122026--volta-à-v5-e-correção-do-perfil-por-medição).

## Pendente: local da altura mínima do solo no modelo 3D (D-01), aberta em 08/12/2026

- **Situação:** NÃO DECIDIDA. Aguarda o proprietário. O pedido P-17 só mexe no assoalho depois desta decisão.
- **Contexto:** a ficha do Drive 1.3 MT dá 155 mm de altura mínima do solo (trava T-16). No modelo, esse ponto é a proteção inferior entre as portas (u 1,6 a 2,8). Na foto 826312, o fundo da cena aparece por baixo do carro nesse trecho. Pela câmera reconstruída, o assoalho ali fica a 0,22 m ou mais. Evidência: PROVÁVEL (uma foto e uma inferência geométrica). [Pedido P-17](../projects/os/hmi/assets/cronos-2024/PEDIDOS-REVISAO.md#p-17--soleira-mais-alta-e-vão-visível-sob-a-carroceria-prioridade-4)
- **Alternativas:**
  - (a) ponto mais baixo sob o motor, em u 0,55 a 1,25. Hipótese do revisor, não verificada.
  - (b) outro ponto, indicado pelo proprietário.
  - (c) manter o assoalho atual e aceitar a diferença na vista de perfil.
- **Registro:** [OS-HMI-3D-35](../projects/os/hmi/assets/cronos-2024/README.md#os-hmi-3d-35--08122026--conferência-milimétrica-travas-e-fotos-de-conferência).

## Experimento v7 do modelo 3D: blueprint e espelho em X, em 08/12/2026

- **Pedido do proprietário:** testar outra forma de modelar o Cronos. A ideia é modelar só a metade X+, com Mirror em X e clipping ligado, usando um blueprint como referência ortográfica de frente, lado e topo, na escala das cotas oferecidas. As etapas são, em ordem: rodas e entre-eixos, silhueta lateral, topo, frente e detalhes. Ao fim de cada etapa, vêm os renders ortográficos e as diferenças em cm. Acima de 2 cm, o trabalho não avança.
- **Organização:** o experimento fica em `projects/os/hmi/assets/cronos-2024/v7-blueprint/` e não altera `modelar.py`, os mestres nem os arquivos de entrega, que o AGENTS.md da pasta atribui ao Codex. Ele não substitui a decisão "Volta à v5" acima. É um teste paralelo.
- **Decisão de método:** o blueprint não tem escala única. Largura e altura da vista frontal diferem 3,7% entre si. Cada eixo passou a usar a escala da sua cota: comprimento 4364, largura 1724 e altura 1516. As alternativas eram a escala única, com largura e altura 3,3 cm fora da ficha, e a escala tirada das rodas desenhadas, com o comprimento 4,4 cm curto. **Registro:** [V7-01](../projects/os/hmi/assets/cronos-2024/v7-blueprint/README.md#v7-01--08122026--blueprint-e-calibração).

## Pendente: rodas do blueprint na etapa 1 do Cronos v7 (D-02), aberta em 08/12/2026

- **Situação:** DECIDIDA em 08/12/2026. O proprietário escolheu a alternativa (a). Até essa escolha, a decisão estava NÃO DECIDIDA e a etapa 1, reprovada.
- **Decisão:** as rodas seguem a ficha. Na etapa 1, os centros das rodas são conferidos contra as setas da cota de 2.521 mm. As bordas dos pneus desenhados e o entre-eixos medido pelos centros desenhados passam a ser itens informativos, marcados como erro do desenho. Nas etapas 2 a 5, a silhueta é comparada sem os contornos dos pneus, com a mesma tolerância de 2 cm.
- **Contexto:** com as rodas da ficha (185/60 R15, com 603 mm, entre-eixos de 2.521 mm e bitolas de 1.463 e 1.500 mm), a borda traseira do pneu traseiro fica 3,1 cm à frente da desenhada. O desenho tem duas inconsistências internas:
  - os centros dos pneus desenhados ficam a 2.547 mm, e não a 2.521 mm, como diz a cota do próprio desenho. O traseiro está 18,5 mm atrás da seta;
  - o pneu desenhado tem cerca de 614 a 625 mm, mais que os 603 mm da ficha.
  Evidência: CONFIRMADO na imagem, conferido nas linhas brutas e no ajuste de círculo com RMS de até 0,19 px. Nenhuma ancoragem com as rodas da ficha fica dentro de 2 cm.
- **Alternativas:**
  - (a) manter as rodas da ficha e conferir as rodas da etapa 1 pela cota de 2.521 mm e pelas setas do desenho, e não pelos pneus desenhados. A diferença de 3,1 cm fica registrada como erro do desenho. As etapas 2 a 5 seguem com a tolerância de 2 cm;
  - (b) modelar as rodas como desenhadas, com cerca de 2.547 mm de entre-eixos e pneu de cerca de 620 mm, ficando 2,6 cm e 1,7 cm fora da ficha;
  - (c) trocar de referência. O vetorial pago (US$ 25) é provavelmente o mesmo desenho em resolução maior e não resolveria a inconsistência. Fotos ortográficas do próprio carro resolveriam;
  - (d) outra regra, indicada pelo proprietário.
- **Registro:** [V7-02](../projects/os/hmi/assets/cronos-2024/v7-blueprint/README.md#v7-02--08122026--etapa-1-rodas-e-entre-eixos).

## Pendente: zonas de material fora da vista de origem na etapa 5 do Cronos v7 (D-03), aberta em 08/12/2026

- **Situação:** DECIDIDA em 08/12/2026. O proprietário escolheu a alternativa (a): corrigir o casco. Até essa escolha, a decisão estava NÃO DECIDIDA e a etapa 5, reprovada e parada.
- **Decisão:** o casco recebe as linhas internas do desenho: cabine, base do para-brisa e da vigia, quina traseira. As zonas de material são conferidas em todas as vistas em que aparecem, com 2 cm, e as silhuetas das etapas 2 a 4 são conferidas de novo. Antes, os defeitos de construção são corrigidos e as linhas da cabine são medidas contra o casco atual.
- **Contexto:** a etapa 5 tem caixas de roda, retrovisores, antena e sombreamento. Essa parte passou, com silhuetas e medidas até 1,97 cm. As zonas de material (vidros, faróis, lanternas e grade) vêm das linhas do blueprint e são projetadas na carroceria na direção da vista em que foram desenhadas. Nessa vista, para-brisa, farol e vigia ficam dentro de 0,6 cm. Grade, janelas e lanternas passam de 2 cm por defeitos de construção pequenos e corrigíveis, além da quina traseira descrita abaixo. Vistas de outra direção, as zonas erram de 7,9 a 17,6 cm no topo:
  - as janelas ficam para fora, porque o casco não tem o estreitamento da cabine. Correção de 08/12/2026, pela medição de `medir_cabine.py`: a linha de cintura ficava em média 5,2 cm para fora (até 8,6 cm), e a borda de cima do vidro, em média 0,5 cm. O texto original dizia "cerca de 10 cm", estimativa pelo render do topo;
  - o para-brisa e a vigia têm a base reta no plano, enquanto no desenho ela é curva;
  - na quina traseira, a lanterna de uma vista passa até 7,1 cm da outra.

  Evidência: CONFIRMADO nos renders de conferência. O casco das silhuetas é o maior sólido compatível com as três vistas e não tem a forma do carro entre elas. Até a etapa 4 isso não aparecia, porque só as silhuetas eram conferidas.
- **Alternativas:**
  - (a) **corrigir o casco** com as linhas internas do desenho: cabine, base do para-brisa e da vigia, quina traseira. As zonas seriam conferidas em todas as vistas em que aparecem, com 2 cm. O primeiro passo é só medir: extrair do topo as linhas da cabine e medir a distância do casco a elas. A carroceria muda, e as silhuetas das etapas 2 a 4 têm de ser conferidas de novo;
  - (b) **conferir as zonas só na vista de origem.** As vistas cruzadas ficam como informação, com o erro registrado. A etapa é aprovada se os defeitos de construção ficarem em 2 cm. O modelo fica com a cabine cerca de 10 cm mais larga que o desenho, documentada;
  - (c) **tirar as zonas da etapa 5.** A etapa 5 é aprovada com caixas de roda, retrovisores, antena e sombreamento. As zonas voltam depois de uma correção do casco;
  - (d) outra regra, indicada pelo proprietário.
- **Recomendação do Claude:** (a). A tolerância de 2 cm é o critério do experimento, e o erro da cabine aparece em qualquer vista que não seja ortográfica. Com (b), o critério passaria a valer só onde a zona é cópia do desenho. Os defeitos de construção são corrigidos em qualquer caso.
- **Registro:** [V7-07](../projects/os/hmi/assets/cronos-2024/v7-blueprint/README.md#v7-07--08122026--etapa-5-detalhes) e [V7-08](../projects/os/hmi/assets/cronos-2024/v7-blueprint/README.md#v7-08--08122026--etapa-5-casco-corrigido-pela-d-03-a).
- **Andamento em 08/12/2026:**
  - cabine, para-brisa e vigia corrigidos no casco: as zonas de vidro passam em todas as vistas, e as silhuetas, com até 2,0 cm;
  - faltam as quinas: lanternas, até 11,5 cm, e o farol visto de cima, até 35,6 cm;
  - a zona do farol no topo entrou por pedido do proprietário durante a etapa.

## Modelo do Cronos 2024 em uso: mestre v5 revisão 38, oficial para o Cronos OS, com o v7 pausado, em 08/12/2026

- **Decisão do proprietário:** "vamos usar o master v5 r38" e, em seguida, "será usado como oficial pro cronos os até a próxima att". O mestre da v5 na revisão 38 é o modelo oficial do Cronos 2024 para o Cronos OS até a próxima atualização.
- **Entregáveis da pasta ainda não promovidos** (conferido em 08/12/2026). `projects/os/hmi/assets/cronos-2024/` tem `modelar.py` igual ao gerador da r38, `12f5d580…`. O `SHA256SUMS.txt` ainda lista `0c7d7b79…` para ele. `cronos-2024.blend` (`d7ae6340…`) e `cronos-2024-agl.glb` (`728fd7d4…`) não são os arquivos da r38. A promoção cabe ao Codex, responsável pelo mestre e pelas entregas: copiar o mestre e o GLB da r38 para a pasta, rodar `validar.py`, atualizar `SHA256SUMS.txt` e registrar no README. Até lá, a referência oficial são os arquivos da r38 em `tools/blender/cronos-v5-lisura-lateral/revisao/`.
- **Arquivos** (conferidos pelo SHA-256 em 08/12/2026, iguais aos da OS-HMI-3D-38 e da 39):
  - `tools/blender/cronos-v5-lisura-lateral/revisao/cronos-2024.blend`, `5b3e1327c8ce13f070c1a066aecd57e82f1f58bca1bf23485da9d9cf553a33d9`;
  - GLB `cronos-2024-agl.glb`, `e49019bcb07d65fa5d6dd738f2249cbcb4fb7af6b8d491ea4b582a7e7bb645c1`.
- **v7:** o experimento por blueprint fica pausado em V7-08, com a etapa 5 reprovada só nas quinas. Não foi descartado. A retomada está no README do v7.
- **O que não muda:** as pendências da v5 continuam como estavam (P-14, P-15 e P-20 em aberto) e o papel de cada agente também: o Codex edita `modelar.py` e o mestre, e o Claude revisa.
- **Registro:** [OS-HMI-3D-40](../projects/os/hmi/assets/cronos-2024/README.md#os-hmi-3d-40--08122026--experimento-v7-blueprint-e-espelho-em-x) e [V7-08](../projects/os/hmi/assets/cronos-2024/v7-blueprint/README.md#v7-08--08122026--etapa-5-casco-corrigido-pela-d-03-a).

## Plugins de agente no Cronos Project: ponytail adotado e ECC removido, em 08/12/2026

- **Pedido do proprietário:** baixar o ECC e o ponytail e usá-los neste projeto. Depois, avaliar se algum dos dois vale a pena.
- **Fontes:**
  - ECC (`affaan-m/everything-claude-code`), plugin `ecc@ecc` 2.2.3, licença MIT, commit `4adeee6732a12d1540f49a4d50a38ce8c97f9a53`;
  - ponytail (`DietrichGebert/ponytail`), plugin `ponytail@ponytail` 5.3.3, licença MIT, commit `ebd8654c2c627f721eb8f9c0d1bd4090a29f9e10`.
  Os hooks dos dois foram lidos antes da instalação.
- **Avaliação:**
  - O ECC tem 328 habilidades, 99 comandos e 72 agentes, quase todos voltados a pilhas web (Django, Laravel, Spring, React e afins). Nenhum trata de Blender para modelagem, firmware, CAN ou automotivo. O agente `planner` é um roteiro genérico de plano. O custo fixo medido por `claude plugin details` é de cerca de 49.970 tokens por sessão. No perfil padrão:
    - o GateGuard bloqueia a primeira edição de cada arquivo e os comandos de terminal;
    - um hook registra todas as chamadas de ferramenta;
    - o MCP do Chrome DevTools roda com `npx`, que baixa e executa um pacote npm, contra a regra 5 do AGENTS.md.
  - O ponytail custa cerca de 640 tokens por sessão e tem 6 habilidades: modo de mudança mínima, revisão, auditoria, ledger de atalhos `shortcut:`, ajuda e placar. As regras coincidem com a regra 10 do AGENTS.md e com a exigência de justificar dependências. Ele preserva o que o usuário pediu, a segurança e "a calibração que o hardware real precisa". Os ganhos divulgados vêm do benchmark do autor e não foram conferidos aqui.
- **Decisão do proprietário:** manter o ponytail e remover o ECC. Alternativas consideradas:
  - manter os dois;
  - manter o ECC com o perfil `minimal`, que ainda custa os mesmos tokens das habilidades;
  - copiar partes do ECC sob a licença MIT.
  Se uma habilidade específica do ECC for necessária no futuro (por exemplo, Kotlin ou Android), a ideia é instalar só ela.
- **Mudanças de ambiente:**
  - plugin `ponytail@ponytail` com escopo local, declarado em `.claude/settings.local.json`, que fica fora do Git. O ECC foi desinstalado, o marketplace `ecc` foi removido e o cache de 74 MB foi apagado;
  - a pasta `tools/rea/node-v24.23.0-win-x64` (Node.js portátil já registrado em [FIRMWARE_TRIAGE](../projects/os/hardware/research/FIRMWARE_TRIAGE.md)) foi acrescentada ao fim do `Path` do usuário do Windows, porque os hooks do ponytail chamam `node`. Para desfazer, basta remover essa entrada do `Path` do usuário. O ledger opcional do ponytail grava uma linha por tarefa em `~/.config/ponytail/band/`. O webhook fica vazio e nada sai da máquina.
- **Observação:** o `Path` do usuário já tinha, antes desta mudança, entradas coladas por espaço em vez de `;`, logo depois do JDK: WindowsApps, VS Code, copilot-shim e fnm. Essas pastas não são encontradas pelo sistema. O defeito não foi corrigido e aguarda o proprietário.
- **Estado:** os plugins só carregam em uma nova sessão do Claude Code, depois de reiniciar o VS Code para que ele veja o novo `Path`. O funcionamento dos hooks ainda não foi testado.

# Arquitetura e escopo

## 3. Organização do ecossistema

```text
Cronos Project
├── Cronos ECU                 Motor, firmware e calibração
├── Cronos BCM                 Carroceria, conforto e configuração
├── Cronos OS                  Infotainment e conectividade
│   ├── Cronos Hardware        Integração física e substituição reversível da Uconnect
│   ├── Cronos HMI             Interface Qt Quick / QML / Qt Quick 3D
│   ├── Cronos Core            Serviços próprios em Rust
│   └── Cronos Mobile          Aplicativo móvel
└── Cronos CAN                 Infraestrutura compartilhada
```

Cronos Hardware e Cronos Mobile são frentes de trabalho do OS, e não etapas obrigatórias para ECU ou BCM. Retrofits são atribuídos ao projeto responsável, com dependências cruzadas registradas. Cronos HMI e Cronos Core são nomes organizacionais propostos nesta revisão. O nome Cronos Studio é reservado para eventual ferramenta de pesquisa/diagnóstico no computador; seu escopo ainda não está definido.

## Arquitetura inicial do Cronos OS — 07/12/2026

**Decisões de escopo aprovadas na conversa com o proprietário:** Qt Quick/QML e Qt Quick 3D substituem Flutter na HMI embarcada; Rust permanece para os serviços próprios; AGL é a base escolhida para desenvolvimento da imagem personalizada (Yocto), sujeita à validação do hardware e do perfil de imagem; iniciar com backend monolítico modular e HMI separada. Retirar e guardar a Uconnect completa, sem depender de sua placa ou componentes na solução final. Preservar os projetos ECU, BCM, OS e CAN compartilhado, seus backlogs e o histórico. Flutter para Mobile não foi revogado.

**Estado de trabalho:** arquitetura documentada; implementação e validação pendentes, exceto provas de conceito anteriores registradas. Nenhum benchmark Qt, integração Qt–Rust ou teste físico é alegado.

### Fronteiras de execução

```text
Cronos HMI (Qt Quick / QML / Qt Quick 3D)
       ↕ D-Bus local (Qt D-Bus/C++ ↔ zbus/Rust)
Cronos Core (Rust; um executável modular)
       ↕ portas internas / adaptadores
Serviços Linux/AGL (systemd, Wayland, áudio, Bluetooth, etc.)
       ↕ interfaces físicas protegidas e validadas
Eletrônica original do veículo (independente da HMI e do Core)

Cronos Mobile → API autorizada do Core (futuro; contrato próprio)
```

HMI e Core são inicialmente dois processos próprios principais no SBC, não contando serviços nativos do AGL nem eventual firmware de proteção independente. A interface apresenta estados e solicita operações; não decodifica CAN nem acessa o barramento. O Core possui módulos internos com interfaces explícitas, chamadas diretas ou eventos locais; não criar um processo por funcionalidade. Agrupar por domínio e extrair um serviço somente quando uma necessidade medida de disponibilidade, isolamento ou recursos justificar. O Core não precisa intermediar o desenho da interface ou todo o tráfego dos serviços nativos. Reutilizar componentes maduros do AGL quando disponíveis e adequados à versão.

### Organização interna proposta (criar somente conforme necessidade)

| Componente | Responsabilidade |
|---|---|
| HMI / shell | Navegação, ciclo de vida das telas, alertas e prioridades visuais |
| HMI / features | Home, veículo, clima, mídia, navegação, configurações e outras funcionalidades conforme escopo |
| HMI / components, themes, scenes | Componentes reutilizáveis, temas, animações e cenas Qt Quick 3D; preservar os ativos existentes |
| HMI / viewmodels | Estado visual, ações e conversão de dados para apresentação |
| Core / system, vehicle, climate, audio, connectivity, diagnostics, configuration | Módulos por domínio, implementados apenas quando houver caso concreto |
| Core / adapters | Interfaces com Linux, simulador, CAN e serviços externos |
| Core / ipc | Fronteira local, serialização, validação e autorização |

**Situação em 09/12/2026:** existem no Core `system`, `vehicle`, `adapters` (só o veículo virtual) e `ipc`, e na aplicação Qt de testes `ipc/`, `qml/`, `dev/` (painel de desenvolvimento, executável separado) e `testes/`. Ver [Core](../projects/os/core/README.md#estrutura-do-código-09122026) e [aplicação Qt](../projects/os/hmi/app/README.md#estrutura). Os demais componentes da tabela continuam como proposta.

A estrutura atual de diretórios é preservada. Não criar esqueletos de módulos vazios. A organização acima é uma proposta de implementação, não uma obrigação de criar pastas ou dependências já. MVVM no frontend e portas/adaptadores no backend são padrões candidatos, usados proporcionalmente à complexidade.

### Dados e comunicação

Preservar o [contrato de leitura existente](../projects/os/README.md#contrato-de-leitura-do-protótipo): identificador, valor, unidade, origem, instante e disponibilidade. O cliente distingue dado indisponível, conexão perdida e valor obsoleto; não apresenta valor anterior como atual. Inicialmente apenas leitura. Separar um futuro caminho de comandos, com autenticação/autorização apropriada, validação e limites. **Decisão de direção inicial — 07/12/2026 (aprovada pelo proprietário):** usar D-Bus para IPC local entre os dois processos, com Qt D-Bus e uma camada C++ mínima no lado HMI, e Rust com zbus no lado Core. Manter QML responsável pela apresentação e o Core pela lógica de negócio. Aproveitar o barramento, serviços e bibliotecas existentes; não construir um protocolo próprio, broker adicional ou camada CXX-Qt sem necessidade demonstrada. Socket Unix/JSON e CXX-Qt permanecem alternativas, não dependências iniciais. Definir o contrato tipado mínimo, versão de interface, permissões do barramento, notificações e recuperação de conexão conforme o primeiro caso de uso. Usar chamadas assíncronas na HMI. A escolha é de arquitetura, ainda não uma validação de compilação, desempenho ou compatibilidade com o perfil AGL. Não usar FFI entre processos. KUKSA/VSS continua candidato, não dependência obrigatória.

### Confiabilidade e recursos

- Não bloquear o loop gráfico nem outras tarefas com operações lentas; usar timeouts, filas limitadas e cancelamento onde aplicável.
- Supervisionar processos com systemd, incluindo política de reinício, limites e watchdog quando implementado. Evitar reinícios ilimitados. Após falha, indicar indisponibilidade e recuperar a conexão; não repetir comandos de atuação automaticamente.
- Módulos Rust no mesmo processo compartilham recursos e domínio de falha: uma falha fatal no Core pode indisponibilizar todos. A separação HMI/Core não garante segurança funcional.
- Preservar comandos físicos e sistemas essenciais originais, inclusive desembaçamento, avisos e condução. O objetivo é que a central possa falhar ou ser desconectada sem afetar funções essenciais, mas isso ainda exige validação elétrica e veicular. CAN inicial somente passivo verificado; avaliar proteção independente, alimentação, falhas elétricas e isolamento antes de qualquer atuação. Ver [SAFETY.md](SAFETY.md).
- Carregar recursos 3D e telas pesadas conforme necessidade e medir RAM, GPU, CPU, boot e estabilidade no alvo. Não presumir que Qt consome menos RAM que Flutter.

### Sequência de desenvolvimento revisada — 07/12/2026

**Aprovado:** planejar as telas e seus conteúdos antes de implementar; em seguida prototipar HMI com dados simulados e definir contratos conforme os casos de uso, desenvolver Core por necessidade e integrar progressivamente. Validar riscos técnicos de Qt/AGL e IPC cedo na implementação, sem repetir ensaios comprovados nem bloquear o planejamento visual. Ver [especificação HMI](../projects/os/hmi/DESIGN.md) e [roadmap vigente](ROADMAP.md).

**Navegação:** MapLibre foi escolhido como motor de renderização de mapas da HMI. Não é motor de rotas nem fonte de trânsito. OpenStreetMap e Valhalla são candidatos; dados/tiles, geocodificação, rotas, tráfego, licenças, integração Qt/AGL e desempenho ainda a validar. Waze e Google Maps são possibilidades externas, não dependências aprovadas.

### Marco técnico de integração (não é a próxima etapa de planejamento)

Preservar o marco técnico existente para a fase de implementação: leitura real de /proc/uptime no Core, disponibilizada via D-Bus à primeira tela Qt, com cliente Qt D-Bus/C++ mínimo e serviço Rust/zbus. Testar fonte indisponível, serviço interrompido e reconexão. Empacotar ambos na imagem AGL para VM quando chegar a fase de integração e empacotamento, antes de hardware físico. A demo Flutter e seus testes permanecem evidência histórica válida, não requisito da nova HMI.

### Decisões pendentes

Versão e perfil Qt/AGL, licenciamento do Qt Quick 3D, contrato D-Bus, configuração e permissões do barramento, versões compatíveis de Qt D-Bus/zbus, hardware e proteção elétrica/CAN, metas de recursos e boot, KUKSA/VSS e API Mobile. Não promover alternativas a requisitos sem aprovação.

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

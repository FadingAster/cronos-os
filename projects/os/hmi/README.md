# Cronos HMI

## Direção vigente — 07/12/2026

HMI embarcada em Qt Quick/QML e Qt Quick 3D, com Qt D-Bus e C++ mínimo; Core Rust separado usando zbus. MapLibre aprovado para renderização de mapas; compatibilidade, fontes e rotas a validar. [Especificação visual e decisões](DESIGN.md) registra a Home, Parking Assist, tema e backlog. Planejar interfaces primeiro, prototipar com simulação depois. Não implementar sem autorização. Uconnect original será retirada e guardada; preservar funções originais e comandos físicos.

**OS-HMI-Q3D-01 · 08/12/2026 · Mestre oficial no Qt Quick 3D.** O GLB do mestre v5 r38 foi convertido pelo `balsam` e renderizado no Qt 6.4.2, no WSL. Resultados:

- hierarquia e pivôs das rodas preservados;
- clearcoat convertido;
- as cores escurecem sem uma conversão de linear para sRGB;
- as manchas nas portas também aparecem no Blender sob a mesma luz.

O ensaio inclui método, capturas, medições indicativas e pendências. [Ensaio do mestre no Qt Quick 3D](ensaios/quick3d-mestre/README.md)

**OS-HMI-03 · 09/12/2026 · Painel de desenvolvimento (OS-006).** Executável separado, `cronos-painel-dev`, que mostra o estado real do veículo virtual e altera portas, fonte de leitura, condição segura, velocidade e chave. Usa o Qt Quick Controls, instalado no WSL com autorização do proprietário. A HMI do produto não ganhou controles de teste. Os 7 casos de teste passaram no WSL. Falta a revisão do proprietário. [Aplicação Qt](app/README.md#os-hmi-03--09122026--painel-de-desenvolvimento-os-006)

**OS-HMI-04 · 09/12/2026 · Vidros e porta-malas (OS-007).** Novo painel na janela de testes com os quatro vidros e o porta-malas do veículo virtual, lidos e comandados pelo `org.cronos.Body1`. Os vidros têm os mesmos botões, com ou sem a posição informada pelo carro. Sem posição, a resposta é "enviado", nunca "confirmado". O porta-malas só abre. O painel de desenvolvimento ganhou vidros, obstáculo, chave em MAR e a falha "posição dos vidros informada". Os 12 casos do novo teste passaram no WSL. Falta a revisão do proprietário. [Aplicação Qt](app/README.md#os-hmi-04--09122026--vidros-e-porta-malas-os-007)

**OS-HMI-02 · 09/12/2026 · Portas do veículo virtual (OS-005).** Na janela de testes, um painel lê as quatro portas no Core e pede para travar ou destravar. O selo SIMULAÇÃO fica visível. O painel mostra pendência, confirmação, rejeição e falta de conexão, e não antecipa resultado. Os 10 casos de teste passaram no WSL. Falta executar no AGL e a revisão do proprietário. A implementação foi autorizada pela prioridade de 09/12 do [roadmap](../../../docs/ROADMAP.md). [Aplicação Qt](app/README.md#os-hmi-02--09122026--portas-do-veículo-virtual)

**OS-HMI-01 · 08/12/2026 · Marco 0.1, cliente D-Bus e tela de teste.** A aplicação Qt lê o uptime do Core por D-Bus, sem bloquear a interface, e mostra "Dado indisponível" e "Sem conexão com o Core" sem reaproveitar o último valor. Os 5 casos de teste passaram no WSL. Falta executar no AGL. [Aplicação Qt](app/README.md)

As seções antigas abaixo são histórico de pesquisa e preservação. A escolha Flutter/embedders foi substituída; as provas de conceito, fontes e critérios de segurança continuam relevantes. Não interpretar funcionalidades candidatas como aprovadas.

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

O [modelo exterior do Cronos Drive 1.3 MT MY2024](assets/cronos-2024/README.md) está disponível em Blender e GLB para a avaliação de visualização 3D na HMI. O registro reúne as dimensões, as fotos e as variantes usadas como referência.

## Funções originais a preservar

**OS-HMI-01 · 05/12/2026 · Fiat Cronos 1.3 manual 2024 do projeto.** O [inventário do proprietário](../../../docs/VEHICLE.md) registra a Uconnect, sensores traseiros, ar-condicionado manual, Hill Holder, controle de tração e estabilidade. A câmera de ré e os sensores dianteiros foram relatados como ausentes. Método documental: comparar o inventário com as seções “Comutador de ignição”, “Conhecendo o seu painel de instrumentos” e “Sensores de estacionamento” do manual Fiat 2023/2024, pp. B-9, C-7 a C-13 e E-21 a E-24, e confrontar os itens de multimídia com a ficha de lançamento brasileira do Drive 1.3 MT de 2022. Evidência **CONFIRMADO** para o conteúdo dos documentos, **DESCONHECIDO** para o funcionamento na unidade onde não há relato ou teste. Trabalho **EM PESQUISA** e critérios de preservação **SUGERIDO**, em complemento às [regras de segurança](../../../docs/SAFETY.md). [Manual Fiat 2023/2024](https://pt.scribd.com/document/736396732/Handbook-Cronos-2023-2024) · [Fiat Drive 1.3 MT 2022](https://www.media.stellantis.com/br-pt/fiat/press/fiat-apresenta-cronos-2022-com-destaque-para-a-serie-s-design-reestilizada)

| Função | O que verificar antes de substituir a original |
|---|---|
| Painel e avisos essenciais | Velocímetro, luzes-espia e avisos originais de freio, ABS/ESC, airbag, cinto e pneus devem continuar independentes da central, inclusive durante boot e reinício. O manual descreve luzes, mensagens e avisos acústicos conforme o quadro. O caminho de cada aviso sonoro na unidade segue em aberto. |
| Sensores traseiros | O proprietário relata arcos de proximidade no quadro de instrumentos. Confirmar onde saem os bipes, se arcos e bipes continuam durante boot ou falha do infotenimento e quem baixa o volume da mídia durante o alerta. O manual descreve atenuação da Uconnect e opção de indicação no quadro conforme configuração. [Observação do proprietário](../../../docs/VEHICLE.md#23-observações-do-proprietário) |
| Uso diário da Uconnect | Mapear volume, mudo, comandos do volante, FM, chamadas e microfone, USB de mídia versus carregamento, Bluetooth e projeção do celular. Verificar quais funções já estão na unidade, inclusive se a projeção é com cabo ou sem fio. A ficha de 2022 serve de referência de equipamentos, com verificação pendente para a unidade 2024. |
| Menus que podem sumir | Conferir onde se ajustam hora e data, unidades, brilho, iluminação, travamento e preferências dos sensores. O manual distribui opções entre painel e Uconnect conforme equipamento. Registrar o que já pode ser configurado pelo painel e quais menus precisam de uma alternativa ao trocar a central. |
| Ignição, tela e bateria | Conferir comportamento em STOP, retomada de áudio, desligamento seguro e consumo em repouso quando houver integração elétrica. A principal dependência é identificar como a Uconnect recebe energia e o estado da ignição. [Registros de energia](../hardware/README.md#comportamento-com-a-ignição-desligada) |

Os critérios acima são propostas de verificação. Nesta sessão, o carro e os acessórios permaneceram fora do ambiente de teste. A fonte dos estados de ré, sensores, volante e ignição segue em aberto para a integração.

**OS-HMI-04 · 05/12/2026 · Quadro, multimídia e quilometragem.** O manual Fiat Cronos 2023/2024, pp. C-4 e C-7 a C-11, indica a quilometragem total no quadro e descreve separadamente os contadores de viagem e a exibição de informações da Uconnect no quadro. O esquema `3590_MY23_SOP_PACK_220118`, rev. 00, mostra o quadro e o rádio como módulos distintos. Método: cruzar a descrição do display e o Trip Computer com a lista de módulos da folha 2 do esquema. Evidência **CONFIRMADO** para o conteúdo dos documentos, **PROVÁVEL** para a continuidade da contagem após uma troca restrita ao rádio com quadro e BCM originais e **DESCONHECIDO** para o armazenamento exato do total e a reação da unidade 2024 à troca. Trabalho **EM PESQUISA**, verificação no futuro retrofit **SUGERIDO**. [Manual Cronos](https://pt.scribd.com/document/736396732/Handbook-Cronos-2023-2024) · [Esquema Cronos MY23](https://pt.scribd.com/document/822819675/ARQUITETURA-ELETRONICA)

A Napro lista o Cronos para procedimentos de alinhamento PROXI. Um boletim Stellantis dos EUA descreve odômetro piscando como possível sintoma de desalinhamento em aplicações daquela publicação. A referência indica o que verificar no diagnóstico e a aplicabilidade ao Cronos do projeto segue pendente. Para a troca de multimídia, verificar em momento autorizado se o total continua visível e a contagem avança normalmente, além da exibição dos avisos e da presença de falhas de comunicação. A etapa atual foi exclusivamente documental. [Napro](https://www.suporte.napro.com.br/knowledgebase.php?article=652) · [Boletim Stellantis S2508000009](https://static.nhtsa.gov/odi/tsbs/2025/MC-11014340-0002.pdf#page=1)

**OS-HMI-05 · 05/12/2026 · Aparência do quadro.** O menu “Config. tela” do manual Cronos 2023/2024, pp. C-7 e C-8, descreve a escolha de informações em posições predefinidas nas versões com display reconfigurável e a seleção da cor de fundo na versão colorida. Método: ler o menu no manual e cruzar com a identificação do quadro como módulo separado no esquema MY23. Evidência **CONFIRMADO** para essas opções no escopo documentado e **DESCONHECIDO** para a variante da unidade, para alterações no firmware e para novos layouts no quadro original. Trabalho **EM PESQUISA**, decisão de escopo **NÃO AVALIADO**. Se houver interesse em mudar o quadro, a primeira dependência é identificar a variante instalada e as opções disponíveis. A consulta foi documental. [Manual Cronos](https://pt.scribd.com/document/736396732/Handbook-Cronos-2023-2024)

### Referências de outros carros

**OS-HMI-02 · 05/12/2026 · Comparação documental.** Evidência **CONFIRMADO** para as funções publicadas nos modelos e configurações abaixo. Trabalho **VALIDADO** para a consulta a manuais e fichas dos fabricantes, com ideias para o Cronos **SUGERIDO**. Método: consultar os equipamentos da versão ou as seções indicadas e identificar, na última coluna, a aplicação proposta e a dependência local. A comparação não verifica compatibilidade com o Fiat.

| Referência | Recurso documentado | Aplicação possível ao Cronos |
|---|---|---|
| Nissan Sentra Exclusive CVT Interior Premium 2025 | Visão 360° e detecção de objetos em movimento. O manual descreve câmeras na frente, nos retrovisores e na traseira. | Usar a apresentação de manobra como referência. Uma visão 360° no Cronos dependeria de câmeras, suas interfaces e calibração. [Versão Nissan](https://www.nissan.com.br/veiculos/dst-home/sentra-my25.html) · [Manual Nissan](https://www.nissan.com.br/content/dam/Nissan/br/site/servicos/manuais/sentra/my25/Manual_do_Propriet%C3%A1rio_-_Nissan%20Sentra_-_2025.pdf#page=146) |
| BMW i5 M60 xDrive, Série 5 MY2024 | QuickSelect no iDrive 8.5 oferece acesso direto a mídia, chamadas e navegação. | Atalhos para funções frequentes cabem na HMI e aproveitam os botões físicos disponíveis. [Documentação BMW](https://newsroom.bmwgroup.com/americas/en-ca/the-all-new-2024-bmw-5-series-en-ca) |
| Honda Civic Advanced Hybrid com myHonda Connect | Consulta ao estado do veículo pelo celular. A disponibilidade depende da versão e do plano. | Avaliar consulta local no Cronos Mobile a dados que o Core já consiga ler. Acesso remoto dependeria de conectividade e permissões próprias. [Honda Brasil](https://www.honda.com.br/automoveis/myhonda-connect) |
| Volkswagen Virtus MY2025 equipado com Park Pilot | O manual mostra alertas visuais por zonas na central e avisos sonoros durante a manobra. | Referência para uma visualização que use apenas as zonas e os estados que os sensores traseiros do Fiat realmente forneçam. [Manual Volkswagen, p. 143](https://www.vw.com.br/idhub/content/dam/onehub_pkw/importers/br/literatura-de-bordo/manual-virtus/my25/Virtus_BR_25B.5B1.VIR_66_LOW.pdf#page=144) |

**Primeira função veicular sugerida.** Preservar os avisos de estacionamento originais e prototipar uma tela de manobra com dados simulados, marcados como tal. A tela pode mostrar as zonas traseiras se uma fonte de leitura validada as expuser. A câmera de ré é uma candidata à primeira adição física depois dessa avaliação. A decisão depende da escolha do proprietário e da interface de vídeo e do sinal de ré identificados.

### Dados para a tela de manobra

**OS-HMI-03 · 05/12/2026 · Contrato proposto para o protótipo.** O manual do Cronos Brasil 2023/2024 e o relato do proprietário sustentam o uso de zona traseira e nível de indicação. O manual distingue arcos fixos e intermitentes e descreve a indicação do obstáculo mais próximo quando há vários. O diagrama elétrico de referência identifica caminhos de sinal e módulos. O formato do sinal entre sensor e PAM e a codificação da mensagem entre módulos continuam **DESCONHECIDO** na unidade 2024. Método: cruzar a tabela de alertas da p. E-24 com as referências elétricas. Evidência **CONFIRMADO** para o comportamento descrito no manual. Trabalho **NÃO INICIADO** na implementação da HMI e contrato **SUGERIDO**. [Manual do Cronos](https://pt.scribd.com/document/736396732/Handbook-Cronos-2023-2024) · [Investigação dos sinais](../../../shared/can/README.md#sinais-a-procurar-no-próprio-cronos)

A HMI pode consultar o mesmo [contrato de leitura do Core](../README.md#contrato-de-leitura-do-protótipo) usado pelo protótipo. A leitura de estacionamento acrescentaria estes campos no valor da resposta:

| Campo | Significado no aplicativo |
|---|---|
| `active` | Indica se a assistência está ativa. |
| `obstacle` | Obstáculo indicado pela fonte. Inclui `zone` (`left`, `center` ou `right`), `arc` (número do arco a exibir) e `flashing` (fixo ou intermitente). Com a assistência ativa e leitura disponível, `null` significa que a fonte informou ausência de detecção. |
| `distance_cm` | Campo opcional de `obstacle`, preenchido somente quando a fonte fornecer distância validada em centímetros. |

Uma leitura indisponível usa o estado `unavailable` do Core e fica sem valor. A tela deve remover o arco anterior ao perder a fonte. O simulador fornece exemplos explícitos de aproximação, ausência de detecção e indisponibilidade. Depois, o adaptador veicular pode traduzir a indicação recebida do carro ou converter uma distância validada em arco, conforme a fonte. A presença dos avisos sonoros e sua cadência são observações separadas da indicação visual. A próxima tarefa de software proposta é testar o contrato com dados simulados antes de selecionar a fonte no veículo. A proposta foi registrada sem ensaio veicular.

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

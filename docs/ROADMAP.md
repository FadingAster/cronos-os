# Roadmap e pesquisa

## Prioridade vigente — interfaces primeiro (07/12/2026)

**Decisão aprovada pelo proprietário:** primeiro planejar quais telas existem e o que cada uma contém, aprovar componentes e composição; só depois discutir e executar a implementação. A sequência de marcos abaixo desta seção, que começava por IPC/uptime, fica como histórico e lista de verificações técnicas, não como prioridade imediata. Preservar testes anteriores e backlogs independentes de ECU, BCM e CAN.

| Ordem | Frente | Estado / critério de avanço |
|---|---|---|
| 1 | Planejamento visual por tela | Em andamento; Home com 12 decisões de componentes/layout e referência HD, Parking Assist aprovado visualmente. Ver [design HMI](../projects/os/hmi/DESIGN.md) |
| 2 | Consolidar composição e funcionalidades | Revisar detalhes restantes da Home; próxima tela sugerida: navegação completa; demais telas conforme aprovação |
| 3 | Prototipar interfaces Qt | Shell, componentes reutilizáveis, dados simulados identificados, estados e navegação; somente após autorização para implementar |
| 4 | Contratos e Core progressivo | Contratos por caso de uso, Rust/zbus e Qt D-Bus; aproveitar leitura de uptime já existente, validar IPC real e falhas se ainda não comprovados. Definir contratos junto às telas, não em bloco tardio |
| 5 | Integração e AGL | Integração de serviços nativos, MapLibre e demais dependências conforme necessidade; build/boot em VM, empacotamento Yocto, testes e medições |
| 6 | Hardware / veículo | Seleção e bancada, proteção, leitura passiva validada, preservação das funções originais e reversibilidade; sem atuação não autorizada |

A avaliação técnica de Qt/AGL, MapLibre e licenças deve ocorrer cedo na fase de implementação; não é pré-requisito para continuar o planejamento visual. Hardware, Master 3D e demais frentes podem avançar independentemente. Sem datas/release prometidos. Não declarar a HMI implementada com base em mockups.

**Ensaio adiantado do marco 0.3 (08/12/2026).** Com o mestre v5 r38 declarado oficial, o proprietário escolheu ensaiar o GLB no Qt Quick 3D antes dos demais passos. O resultado está em [OS-HMI-Q3D-01](../projects/os/hmi/ensaios/quick3d-mestre/README.md):

- a importação funciona, com hierarquia e pivôs corretos;
- as cores precisam de conversão de linear para sRGB;
- a imagem AGL precisará de `qtquick3d`.

O ensaio usou Qt 6.4.2 em desktop. Os critérios de saída do 0.3 continuam abertos para o Qt 6.12 e para o alvo. O próximo ensaio técnico sugerido é repetir o teste com Qt 6.12. A ordem 1 e 2 desta tabela não mudou.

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

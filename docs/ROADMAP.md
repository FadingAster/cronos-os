# Roadmap e pesquisa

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

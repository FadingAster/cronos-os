# Inventário do veículo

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

### 2.1.1. Comportamento documentado no manual oficial (linha 2024)

**VEH-MAN-01 · 09/12/2026 · Portas, vidros, porta-malas, luzes, painel e sensores de ré.** O proprietário reconfirmou nesta data que o carro é um Cronos 1.3 2024 manual. Atributos:

- Evidência **CONFIRMADO** para o que o manual oficial diz, e **DESCONHECIDO** para esta unidade enquanto não houver as observações listadas abaixo. O manual cobre a linha inteira e marca muitos itens como "se equipado" ou "para versões/mercados".
- Trabalho **EM PESQUISA**.
- Escopo **SUGERIDO**: usar estes dados para ajustar o veículo virtual e os contratos.

**Fonte e método.**

- Manual de Uso e Manutenção do Cronos, edição `2024_2024`, baixado do servidor oficial da Fiat ([PDF](https://servicos.fiat.com.br/content/dam/fiat/products/handbooks/359/2024/handbook-cronos-2024_2024.pdf)). SHA-256 `77ad674f…`. O PDF fica fora do repositório.
- O texto foi extraído com `pdftotext -raw`, e as passagens foram localizadas por busca e lidas na íntegra.
- A edição `2023_2024` (`d95ca717…`) tem o mesmo texto, salvo um trecho sobre a partida do motor.
- As páginas citadas são as impressas no manual.

| Sistema | O que o manual diz | O que muda para o Cronos OS |
|---|---|---|
| Destravar pela chave | Por padrão, um toque destrava as quatro portas. Com a opção "Destrav. remot." ligada, um toque abre só a porta do motorista e dois toques abrem as quatro. A opção fica no menu "Portas e Travas" do computador de bordo, "para versões/mercados onde previsto" (pp. B-6, C-10) | Abrir só a porta do motorista é provavelmente uma **configuração do BCM**, não uma mudança de hardware. Falta ver se o menu aparece neste carro |
| Menu "Portas e Travas" | "Fechamento aut. portas" (trava com o carro em movimento), "Desbloq. portas saída" (destrava a porta aberta para sair; a do motorista é a "tranca mestre"), "Luzes ao trancar", "Buzina ao trancar", "Destrav. remot." e "Passive Entry" (se equipado) (p. C-10) | Estas são as opções que o veículo virtual pode oferecer, marcadas como documentadas e não confirmadas |
| Travamento automático | Com todas as portas fechadas, trava a cerca de 20 km/h (função "Autoclose") (p. B-13) | O simulador precisa de uma velocidade para reproduzir isso |
| Botão central e LED | O botão no centro do painel trava e destrava. O LED fica aceso se alguma porta estiver destravada ou aberta, só nos 2 minutos após a chave ir para STOP (p. B-13) | É um indicador agregado para o carro inteiro, não um por porta |
| Travar com porta aberta | O travamento pela chave pode ser ativado com o porta-malas e/ou portas abertas (p. B-14) | Não rejeitar comando por porta aberta sem confirmação no carro |
| Porta aberta no painel | Um único símbolo: "uma ou mais portas" não estão fechadas. Com o carro em movimento, há aviso sonoro. O capô e o porta-malas têm símbolos próprios (pp. C-21, C-22) | ~~Risco para o contrato~~ Reduzido pelo [VEH-OBS-01](#231-respostas-do-proprietário-de-09122026): segundo o proprietário, o painel deste carro mostra qual porta está aberta. Então o estado de cada porta chega ao painel. O caminho por onde chega continua **DESCONHECIDO** |
| Travamento de emergência | Sem bateria, cada porta é travada à mão; a do motorista tem cilindro de chave (pp. B-14, B-15) | Nenhuma |
| Vidros | Elétricos, com os traseiros "se equipado". Os botões têm toque único ("contínuo automático") e antiesmagamento. Funcionam em MAR e por cerca de 1 min após STOP; abrir uma porta dianteira encerra esse tempo. O motorista bloqueia os vidros traseiros (pp. B-52, B-53) | O manual não fala em sensor de posição do vidro: a posição continua **DESCONHECIDA** |
| Porta-malas | A trava é elétrica e se desativa com o carro em movimento. Abre pelo botão na tampa quando destravado, ou com dois toques na chave. Há símbolo de porta-malas aberto (pp. B-56, B-57, C-22) | Estado aberto/fechado documentado no painel; a origem do sinal é **DESCONHECIDA** |
| Luzes | DRL com ignição em MAR. A DRL apaga quando a seta é acionada. Faróis automáticos por "sensor crepuscular" nas versões equipadas. O atraso para apagar os faróis é configurável em 0, 30, 60 ou 90 s (menu do painel ou Uconnect), e o Follow me home vai de 30 a 210 s (pp. B-29 a B-31) | **PROVÁVEL:** o "sensor de luminosidade" do inventário (2.1) é o sensor crepuscular dos faróis automáticos |
| Painel (Trip) | Trip A e Trip B com distância, consumo médio e tempo de viagem. "Autonomia" e "Consumo instantâneo" não podem ser zerados (pp. C-10, C-11) | São estes os dados de viagem que o painel original calcula. Não se sabe se estão disponíveis na rede |
| Sensores de ré | Apito cada vez mais rápido, contínuo abaixo de cerca de 30 cm. Inibidos acima de 11 km/h. Só o obstáculo mais próximo conta. A tela do painel mostra um arco por área só com a opção "Sinal acústico e display" do menu de configurações da **Uconnect**. Durante o apito, **a Uconnect abaixa o próprio volume** (pp. E-21 a E-23) | Ao retirar a Uconnect, a nova central precisa abaixar o volume da mídia durante o apito. Também fica em aberto onde a opção do display passa a ser ajustada |
| Outras configurações | O manual remete "todas as outras possíveis regulagens" ao suplemento da Uconnect (p. C-10) | O suplemento da Uconnect ainda não foi lido. Ele mostra quais menus somem com a troca da central |

O manual não fala em ângulo de esterçamento. A disponibilidade desse dado continua **DESCONHECIDA**.

**Observações a fazer no carro.** Todas com o carro parado e sem ferramentas. Fotos das telas ajudam. As respostas de 09/12/2026 estão no [VEH-OBS-01](#231-respostas-do-proprietário-de-09122026).

1. **Pendente:** no menu do painel (computador de bordo), há a opção "Portas e Travas"? Quais itens aparecem? Em especial "Destrav. remot." O "Fechamento aut. portas" parece ligado, pelo relato de que o carro trava sozinho ao acelerar.
2. Respondido: a chave é de lâmina com controle remoto, sem Passive Entry.
3. Respondido: os vidros traseiros são elétricos. O toque único em cada vidro não foi verificado.
4. Respondido: o comando de luzes tem a posição automática.
5. Respondido: o painel indica qual porta está aberta.
6. **Pendente:** no menu de configurações da Uconnect, quais opções existem sobre portas, luzes e sensores de estacionamento?

**Próxima ação.** Com as respostas, ajustar o veículo virtual: cada comportamento documentado e não confirmado entra como opção que se liga e desliga. Ler também o suplemento da Uconnect. Depois disso, o OS-006 (painel de desenvolvimento) já nasce com os controles certos. *(09/12: veículo virtual ajustado e suplemento lido; ver 2.1.2.)*

### 2.1.2. Configurações do carro que passam pela Uconnect

**VEH-UCO-01 · 09/12/2026 · Menus do painel e da Uconnect 7".** Atributos:

- Evidência **CONFIRMADO** para o que os dois documentos dizem. **PROVÁVEL** que o menu da Uconnect se aplique a este carro, porque a fonte é de outro modelo e de outra época. **DESCONHECIDO** para a unidade do proprietário, até a pergunta 6 do VEH-MAN-01.
- Trabalho **EM PESQUISA**.
- Escopo **SUGERIDO**.

**Fontes e método.**

- **Uconnect.** A Fiat não publica um suplemento da Uconnect só para o Cronos 2024. Procurei nos sites da Fiat Brasil, da Fiat Argentina e no portal de pós-venda eLum. O documento oficial mais próximo é o manual da Uconnect 7" da Fiat Argentina, feito para o Argo: edição 60355971, X/2017, em espanhol, SHA-256 `58891eea…` ([PDF](https://servicios.fiat.com.ar/content/dam/fiat/argentina/manuales/argo/Fiat%20Argo%20-%20Uconnect.pdf)).
  - Argo e Cronos compartilham a central de 7". Isso é relato de fórum, não confirmação.
  - A central do Cronos 2024 tem Android Auto e CarPlay sem fio, segundo o [site oficial](https://cronos.fiat.com.br/), então pode ser uma versão mais nova que a de 2017.
- **Painel.** O menu do painel foi lido no manual do Cronos 2024 (pp. C-5 a C-10). As páginas citadas abaixo são as impressas em cada manual.

| Configuração | Painel do Cronos 2024 | Uconnect 7" (manual do Argo) | Ao retirar a Uconnect |
|---|---|---|---|
| Portas e travas: travamento automático, destravar ao sair, luzes ao trancar, destravar só o motorista, Passive Entry | Sim (C-10) | Sim (C-24, C-25) | Continuam ajustáveis pelo painel |
| Luzes: sensibilidade do sensor dos faróis, tempo dos faróis após desligar, luzes internas | Sim (C-9, C-10) | Sim, mais liga/desliga da DRL e das luzes de cortesia e curva, "donde previsto" (C-24) | A maior parte continua no painel. DRL e luzes de cortesia só aparecem na Uconnect, se existirem neste carro |
| Sensor de ré: volume do apito | Sim, "Vol. ParkS. tras." (C-9) | Sim (C-23) | Continua no painel |
| Sensor de ré: só som, ou som + arcos no painel | Não. O manual do Cronos manda ajustar na Uconnect (E-23) | Sim, "Sólo aviso" ou "Aviso + imagen" (C-23) | **Só existe na Uconnect.** Sem ela, fica preso no último valor. O proprietário vê os arcos (VEH-PARK-01), então hoje está em som + painel. Mudar isso no Cronos OS exigiria escrever na rede do carro, fase futura e só com autorização |
| Idioma, unidades, hora e data | Sim (C-8, C-9) | Sim (C-21 a C-23) | Continuam no painel. O Cronos OS terá as próprias |
| Airbag do passageiro, aviso do cinto, volume dos avisos, sensor de chuva | Sim, só no painel (C-9) | Sensor de chuva sim | Nada muda. O airbag está **fora do escopo** do Cronos OS |
| Chamadas e navegação mostradas no painel ("Ver telefone", "Ver navegação") | Sim. O painel mostra o que recebe da Uconnect (C-8, C-9) | Fonte dos dados | **O painel deixa de mostrar chamadas e navegação.** Repor isso exigiria o Cronos OS enviar dados ao painel pela rede. Hoje é **DESCONHECIDO** se isso é viável |
| Funções da própria central: volume conforme a velocidade, tempo ligada após desligar o carro (60 min), brilho e som da tela, projeção automática do celular | Não | Sim (C-22, C-26) | O Cronos OS precisa ter as suas (backlog de mídia e sistema) |
| Baixar o volume quando o sensor de ré apita | Não | É a Uconnect que faz (manual do Cronos, E-23) | O Cronos OS precisa saber quando o sensor apita e baixar a mídia (OS-013 e OS-014) |

**Dados que o painel mostra** (pp. C-6, C-7): consumo instantâneo e médio, autonomia, pressão dos pneus pelo sistema indireto iTPMS (se equipado), horas do motor, temperatura do óleo (se equipado), revisão e tensão da bateria. São candidatos à telemetria do OS-009. A origem de cada um é **DESCONHECIDA**.

**Próxima ação.** Confirmar no carro (pergunta 6 do VEH-MAN-01) se o menu da Uconnect do Cronos 2024 tem estes itens. Em especial, o tipo de aviso do sensor de ré e a DRL.

### 2.2. Identificação pendente

- Versão comercial, ano-modelo e códigos dos módulos.
- ECU: fabricante, família, part number, revisão de hardware, microcontrolador, software e calibração.
- BCM: fabricante, part number, revisão e firmware.
- Uconnect: fabricante, modelo, etiqueta, part number, revisão, processador, RAM, armazenamento e firmware.
- Topologia das redes, velocidades, protocolos, acesso por OBD e eventual Security Gateway (SGW).
- Configurações existentes e funcionalidades realmente suportadas.
- Identificação e procedência do pacote de atualização da multimídia já mencionado.

Magneti Marelli IAW 10GF e Continental Uconnect VP2 são referências de pesquisa, não identificações confirmadas desta unidade. Não presumir pinagens, firmware, mapas, endereços ou compatibilidade a partir desses nomes.

### 2.3. Observações do proprietário

**VEH-EXT-01 · 07/12/2026 · Pintura do Cronos 2024 do projeto.** O proprietário informou em conversa que o carro é branco perolado. Evidência **CONFIRMADO** para o relato e **DESCONHECIDO** para o código de tinta e a tonalidade exata. Trabalho **CONCLUÍDO** para registrar a informação. Escopo **APROVADO** para aplicá-la ao [modelo exterior](../projects/os/hmi/assets/cronos-2024/README.md). A conferência do tom depende de uma foto bem iluminada ou do código de pintura da unidade.

**VEH-PARK-01 · 05/12/2026 · Sensores traseiros do Cronos 1.3 manual 2024 do projeto.** Em conversa, o proprietário relatou que o quadro de instrumentos mostra traços curvos, parecidos com o ícone de Wi-Fi, para indicar a proximidade de um obstáculo atrás do carro. A indicação descrita é gráfica, por arcos. Evidência **CONFIRMADO** para o relato registrado e **DESCONHECIDO** para o sinal recebido pelo quadro ou pela multimídia. Trabalho **EM PESQUISA** e uso como referência para a tela de manobra **SUGERIDO**. Método: registrar o relato e comparar com a descrição dos arcos no manual. A consulta foi documental. Para usar os dados do veículo em uma futura tela, será preciso identificar quais faixas ou zonas a fonte disponibiliza. [Manual Fiat 2023/2024, p. E-23](https://pt.scribd.com/document/736396732/Handbook-Cronos-2023-2024)

### 2.3.1. Respostas do proprietário de 09/12/2026

**VEH-OBS-01 · 09/12/2026 · Respostas às observações do [VEH-MAN-01](#211-comportamento-documentado-no-manual-oficial-linha-2024).** Feitas de memória, em conversa, sem estar no carro. Atributos:

- Evidência **CONFIRMADO** para o relato e **PROVÁVEL** para o equipamento, até haver uma foto ou observação dirigida.
- Trabalho **EM PESQUISA**: as perguntas 1 e 6 seguem pendentes.
- Escopo **SUGERIDO**: usar no veículo virtual.

| Item | Relato | Consequência |
|---|---|---|
| Porta aberta | O painel mostra qual porta está aberta | O manual descreve um símbolo genérico, mas o painel deste carro distingue as portas. Então o estado de cada porta chega ao painel, e o contrato por porta do Cronos OS continua válido. O caminho desse sinal (rede ou fio) é **DESCONHECIDO** e será investigado na frente CAN |
| Chave | Lâmina com botões, sem acesso sem chave | As opções "Passive Entry" do manual não se aplicam. O veículo virtual não precisa delas |
| Vidros traseiros | Elétricos | Os quatro vidros entram no OS-007. O toque único e a posição de cada vidro continuam por verificar |
| Luzes | O comando de luzes tem posição automática. O proprietário primeiro achou que as luzes eram manuais, depois confirmou o automático numa posição do comando. A posição exata ficou imprecisa no relato | Reforça (**PROVÁVEL**) que o "sensor de luminosidade" do inventário (2.1) é o sensor crepuscular dos faróis automáticos |
| Travamento automático | O carro trava sozinho logo depois de uma acelerada ao sair de casa | Combina com o "Autoclose" do manual (cerca de 20 km/h). O recurso fica **PROVÁVEL** presente e ligado nesta unidade. A velocidade exata não foi medida |
| Destravar só o motorista | Um toque na chave destrava as quatro portas. O proprietário acredita que a opção "Destrav. remot." exista, mas nunca mexeu nela | O comportamento atual é o padrão do manual. A existência da opção continua **DESCONHECIDA** até a pergunta 1 |
| Menus | O menu "Portas e Travas" do painel e os menus da Uconnect não foram consultados | As perguntas 1 e 6 continuam pendentes |

### 2.3.2. Vidros: relato de 09/12/2026

**VEH-OBS-02 · 09/12/2026 · Posição e proteção dos vidros.** Relato do proprietário em conversa, sem estar no carro. Atributos:

- Evidência **CONFIRMADO** para o relato. A existência de um sinal de posição do vidro continua **DESCONHECIDA**.
- Trabalho **EM PESQUISA**.
- Escopo **APROVADO** para o veículo virtual: posição opcional, com os mesmos comandos nos dois casos (OS-007).

| Item | Relato | Consequência |
|---|---|---|
| Posição do vidro | O proprietário não sabe se o carro informa a posição: o carro não a mostra "em lugar nenhum". Ele supõe que dê para ler o sinal de aberto ou fechado. Ele também notou que, com o Cronos OS desligado, um vidro movido pelo botão físico não ficaria registrado | O contrato aceita os dois casos: com posição, a tela mostra o vidro abrindo e fechando; sem ela, só os botões abrir e fechar. Se a posição vier da rede do carro, o Cronos OS lê o estado atual ao ligar e não precisa de histórico. Se não vier, nenhum histórico guardado resolve, porque o botão físico move o vidro sem o Cronos OS saber |
| Proteção | "Fechar um vidro não prende a mão de ninguém; o vidro tem limitação para isso" | Coincide com o antiesmagamento do manual (pp. B-52 e B-53). Se ele também age quando o pedido chega pela rede, e não pelo botão, é **DESCONHECIDO** até o teste no carro |
| Porta-malas | O Cronos OS pode só pedir ao BCM para abrir | Só abrir, sem fechar e sem os dois toques da chave |

**Próxima ação.** Na investigação da rede do carro (frente CAN), procurar o estado dos vidros e o pedido de abertura do porta-malas. Não enviar nada ao carro sem autorização.

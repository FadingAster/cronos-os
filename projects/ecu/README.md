# Cronos ECU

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

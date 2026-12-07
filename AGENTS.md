# Instruções para agentes do Cronos Project

Comece pelo [README](README.md), pelo [roadmap](docs/ROADMAP.md) e pelos documentos da frente em questão. O Cronos Project tem escopo próprio. Preserve a documentação das demais iniciativas em Downloads.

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

Os projetos ECU, BCM e OS têm backlogs independentes. Consulte [segurança e privacidade](docs/SAFETY.md) antes de trabalhar com veículo, comunicação ou firmware.

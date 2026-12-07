# Cronos OS — triagem do pacote candidato da Uconnect

Registro de 03/12/2026. [Documento mestre](../../../../README.md).

## Arquivo e procedência

| Campo | Observação |
|---|---|
| Caminho relativo ao projeto | `firmware/original/Actualizacion-Fiat-271123.zip` |
| Tamanho | 1.617.712.317 bytes |
| Última modificação observada | 25/11/2026 às 15:26:11 UTC |
| SHA-256 do ZIP | `6703ccebcfe9f836f160d2d2c7e69e96f3ca9ef3ea6ee2b2e19d63f1ca5561f1` |
| Procedência | O metadado local Zone.Identifier registra o host postventa-stellantis.wetransfer.com. A página oficial aponta para uma transferência com o mesmo nome-base do arquivo local. A equivalência byte a byte e a aplicabilidade ao veículo seguem pendentes. |

## Evidências

- O arquivo começa com `50 4B 03 04 14 00 08 00`. A API ZIP do .NET leu o diretório central e retornou duas entradas.
- A entrada principal `FCA_R1L_AtlMi_00.62.00.23.00_838-full-0062002300-user_SEL_SEC_224003-ROW.swpkg` tem tamanho descompactado declarado de 1.617.217.798 bytes. A segunda entrada tem 773 bytes e fica em `__MACOSX/`, com prefixo `._`.
- Os primeiros 512 bytes da entrada principal foram lidos em memória. O cabeçalho começa com um objeto JSON que declara `Package_Version` igual a `00.62.00.23.00` e `Format_Version` igual a `VUPFMT02`.

| Membro declarado | Tamanho declarado (bytes) |
|---|---:|
| `FWEK_M-CPU` | 256 |
| `MCPU` | 1.615.114.720 |
| `FWEK_V-CPU` | 256 |
| `VCPU` | 2.102.352 |

Os membros acima são campos do manifesto interno. A estrutura completa, os formatos dos membros, a arquitetura dos processadores, a presença de partições ou executáveis e a integridade da entrada inteira seguem sem validação. Nenhum arquivo interno foi extraído para disco e o pacote não foi executado. A causa da falha anterior segue desconhecida. Nenhum log dessa tentativa foi identificado no inventário local.

## Ambiente

| Verificação | Resultado |
|---|---|
| `java -version` e `javac -version` | Temurin 25.0.5.1, ambos com código 0. Caminho base em `C:/Program Files/Eclipse Adoptium/jdk-25.0.5.10002-hotspot/bin/`. |
| `tar --version` | Windows bsdtar 3.8.9, código 0. |
| `wsl --list --quiet` | `Wsl/EnumDistros/Service/E_ACCESSDENIED`, código -1. Distribuições não verificadas. |
| Ghidra | ZIP local `ghidra_12.2_PUBLIC_20261016.zip` lista `ghidraRun.bat` e `support/analyzeHeadless.bat` sob `ghidra_12.2_PUBLIC/`. Inicialização e compatibilidade com o JDK pendentes. |
| Git, REA, Python, 7-Zip e Binwalk | Executáveis não encontrados no PATH. Não havia metadados Git na raiz de Downloads. |

Método de reprodução no PowerShell. Usar `Get-Item` e `Get-FileHash -Algorithm SHA256` no ZIP. Carregar `System.IO.Compression.FileSystem`, abrir o ZIP com `[IO.Compression.ZipFile]::OpenRead(...)`, listar `Entries` e abrir a entrada `.swpkg` com `Open()`. Ler somente o prefixo em um buffer e fechar os streams. O SHA-256 acima é do ZIP externo.

## Verificação de aplicabilidade — 03/12/2026

- A [Stellantis lista o Cronos Drive 1.3 manual no MY2024](https://www.media.stellantis.com/br-pt/fiat/fiat-cronos-my-2024). A [oferta da Murano Fiat para essa combinação](https://fiatmurano.com.br/ofertas/drive-1-3-manual-0ee3907d-60d8-41ff-b754-11765f295fef) lista Uconnect de 7 polegadas. Essas referências documentam a configuração comercial. A identificação da unidade instalada como Continental VP2 permanece em aberto.
- O host de download registrado pelo Windows indica uma possível origem de pós-venda. A pesquisa no [portal argentino de atualização](https://servicios.fiat.com.ar/actualizacion-central-multimedia.html) e no [portal brasileiro de atualização](https://servicos.fiat.com.br/central-de-atualizacoes/central-multimidia.html) não forneceu uma correspondência verificável entre o ZIP local, a versão `00.62.00.23.00` e a Uconnect do Cronos brasileiro MY2024.
- Resultado: compatibilidade indeterminada. Para concluir, cruzar a versão instalada e, se necessário, o part number da central com a elegibilidade informada pela Fiat para essa unidade.

## Leitura integral do ZIP — 03/12/2026

As duas entradas foram descompactadas em memória em blocos de 1 MiB com `java.util.zip.ZipInputStream` no Temurin 25.0.5.1. A leitura até o fim validou os tamanhos e CRC-32 das entradas. `MessageDigest` calculou SHA-256 sobre os bytes descompactados. Após a leitura, `Get-FileHash -Algorithm SHA256` retornou o mesmo hash já registrado para o ZIP externo. Nenhuma entrada foi gravada em disco ou executada.

| Entrada | Bytes lidos | CRC-32 | SHA-256 |
|---|---:|---|---|
| `.swpkg` | 1.617.217.798 | `8b009e20` | `c605bf8d94cbe3f545315cda05f56950e3ca15b2c630eee6c58e4b3c88d0eebe` |
| Entrada auxiliar `__MACOSX/._…` | 773 | `4a2b7c91` | `9530e545addd34c07e96939ba41692b264c66b97cc8f0d617c106c375c5817c4` |

O objeto JSON inicial mede 214 bytes. Os quatro tamanhos declarados somam 1.617.217.584 bytes. Juntos, correspondem ao tamanho integral da entrada. Isso sustenta a hipótese de membros contíguos na ordem do manifesto. Sob essa hipótese, os deslocamentos iniciais, a partir de zero, são 214 para `FWEK_M-CPU`, 470 para `MCPU`, 1.615.115.190 para `FWEK_V-CPU` e 1.615.115.446 para `VCPU`.

Uma segunda leitura com `ZipArchiveEntry.Open()` verificou os prefixos nos deslocamentos candidatos de `MCPU` e `VCPU`. As assinaturas iniciais testadas (ELF, MZ, ZIP, gzip, XZ, Zstandard, 7z, SquashFS e UBI) não corresponderam. O teste se limita aos dois inícios calculados. Formato interno, arquitetura dos processadores, autenticidade do firmware e relação com funcionalidades da Uconnect seguem indeterminados. CRC-32 e SHA-256 registram integridade da leitura e identidade dos arquivos.


## Varredura interna de assinaturas — 03/12/2026

Varredura local em Java Temurin 25.0.5.1, com `ZipFile.getInputStream()` e blocos de 1 MiB com sobreposição de 95 bytes para verificar cabeçalhos atravessando a fronteira do buffer. Percorreu 1.615.114.720 bytes da região candidata de `MCPU` e 2.102.352 bytes da de `VCPU`, usando os deslocamentos inferidos do manifesto. O processo terminou com código 0 e confirmou fim do fluxo após a região de `VCPU`.

| Região | Correspondências brutas | Candidatos após conferência inicial |
|---|---|---|
| `MCPU` | 78 prefixos gzip, 1 UBI e 1 Zstandard. Zero para ELF, ZIP, XZ, 7z e SquashFS. | 0 |
| `VCPU` | Zero para os oito formatos testados. | 0 |

A conferência foi preliminar. Para gzip, verificou bits reservados e valores usuais do campo de sistema de origem. Para UBI, exigiu a versão de cabeçalho 1. Para Zstandard, verificou bits reservado e não usado no descritor. As ocorrências brutas em `MCPU` falharam nesses critérios. O resultado se aplica às assinaturas e aos critérios testados. Não identifica o sistema operacional, a forma de empacotamento interno ou o uso de criptografia.

Uma consulta pública anterior por `VUPFMT02` e pelo identificador do pacote não encontrou especificação aplicável. O proprietário informou que o ZIP veio do site de atualização da Fiat Argentina. A correspondência nominal com o link oficial foi verificada na seção abaixo. Se houver outra atualização oficial da mesma família disponível para comparação, registrar sua versão e origem e verificar se repete o manifesto e os limites de blocos antes de interpretar o conteúdo.


## Origem e busca por uma segunda versão — 03/12/2026

- O HTML obtido diretamente da [página oficial de atualização da Fiat Argentina](https://servicios.fiat.com.ar/actualizacion-central-multimedia.html) aponta o botão de download para uma [transferência WeTransfer](https://we.tl/t-yLjkKHCk5H5OFyCq). A consulta seguiu o redirecionamento até `postventa-stellantis.wetransfer.com`, com HTTP 200, e a página da transferência contém o nome-base `Actualizacion-Fiat-271123`. O nome corresponde ao ZIP local e o host coincide com o metadado do Windows. Nenhum arquivo foi baixado nesta busca. A equivalência byte a byte com a versão hospedada permanece pendente.
- As instruções da página mencionam iniciar a atualização a partir de `23.03.67.12`. Essa menção descreve a versão de partida segundo as instruções. A versão declarada no manifesto do arquivo local é `00.62.00.23.00`.
- O [portal público brasileiro de atualização da central](https://servicos.fiat.com.br/central-de-atualizacoes/central-multimidia.html) mostrou links para Toro, Fastback e Pulse. A [outra página argentina encontrada](https://servicios.fiat.com.ar/actualizacion-central-multimedia-toro-pulse.html) refere-se a Toro e Pulse. A busca não confirmou nenhum desses pacotes como membro da mesma família `VUPFMT02`.
- A comparação diferencial permanece pendente por falta de uma segunda amostra oficial confirmada. Retomar se surgir outro download da mesma central ou da mesma família identificada no manifesto.


## Ambiente REA configurado — 03/12/2026

- Instalação anterior identificada: REA 6.10.1 no cache npm usado pelo Cline. O Codex estava sem registro REA. O registro anterior do Cline foi preservado.
- Windows: Node.js portátil 24.23.0 com SHA-256 conferido, REA 7.0.0 e Ghidra 12.2 com ZIP validado pelo hash da [publicação oficial](https://github.com/NationalSecurityAgency/ghidra/releases/tag/Ghidra_12.2_build). O registro MCP `rea` respondeu a `initialize` e `tools/list`. O diagnóstico `rea doctor --provider ghidra --json` identificou bloqueio do módulo nativo do REA pelo Windows Application Control.
- Linux: Ubuntu 24.04 no WSL 2, separado da distribuição Docker existente. Em `/opt/cronos-rea` estão Node.js 24.23.0, REA 7.0.0, Ghidra 12.2, Binwalk 3.1.0 e Unblob 26.6.4. O JDK 25.0.5.1 veio do Ubuntu. O Binwalk precisou do Rust 1.85 porque a dependência font-kit rejeitou o Rust 1.75 padrão. Os 15 executáveis listados por `unblob --show-external-dependencies` foram encontrados. A [documentação de firmware do REA](https://github.com/morluto/rea/blob/main/docs/guides/firmware/firmware-analysis.md) descreve esse fluxo em Linux.
- Codex: `rea_firmware` registrado via `wsl.exe`, com usuário Linux sem privilégios administrativos, confirmação de chamadas e ferramentas de análise estática. Backups do TOML foram criados antes de cada adição no diretório de configuração do Codex. `codex mcp get rea_firmware` confirmou o registro e o comando configurado respondeu a `initialize` e `tools/list`, anunciando as ferramentas de inspeção, extração e análise de funções.
- Testes funcionais no Ubuntu: `inspect-firmware-regions` encontrou gzip numa amostra sintética, `extract-firmware` extraiu a mesma amostra com conteúdo idêntico e `function` localizou `main` numa amostra ELF compilada para o teste. O ZIP da Uconnect manteve seu SHA-256.
- Teste após recarregar o Codex: o MCP `rea_firmware` respondeu a `inspect_firmware_regions`. O Binwalk 3.1.0 identificou gzip no deslocamento zero do arquivo de referência `/usr/share/doc/bash/changelog.Debian.gz`, com código 0. O limite anunciado de 128 MiB por entrada exige inspeção por regiões ou outra estratégia para cobrir integralmente o `.swpkg` de 1.617.217.798 bytes.
- Retomada com REA: planejar a inspeção do `.swpkg` dentro do limite de entrada e comparar o resultado com a varredura anterior. Os testes de instalação usaram amostras sintéticas. O reconhecimento de `VUPFMT02` pelo REA permanece sem validação.


## Varredura integral com REA — 03/12/2026

O REA 7.0.0 chamou o Binwalk 3.1.0 em 13 janelas de até 120 MiB, com sobreposição de 64 KiB. O script leu a entrada diretamente do ZIP, converteu os deslocamentos das janelas para deslocamentos absolutos no `.swpkg` e deduplicou ocorrências por posição e tipo. A leitura cobriu 1.617.217.798 bytes e confirmou o SHA-256 interno já registrado. O SHA-256 do ZIP externo também foi conferido. A primeira tentativa falhou por causa da estrutura da resposta JSON da CLI. Após ajustar a leitura do relatório, a varredura completa e as checagens independentes saíram com código 0.

| Tipo indicado pelo Binwalk | Candidatos | Checagem independente |
|---|---:|---|
| zlib | 1.298 | Zero fluxos completos que passaram pela descompressão e verificação de checksum do zlib nas faixas testadas. |
| GPG | 435 | Zero assinaturas interpretáveis pelo GnuPG nas faixas reportadas. Esta checagem verifica a estrutura, sem atestar assinatura criptográfica. |
| Motorola S-record | 140 | Zero candidatos com primeiro registro ASCII de tamanho e checksum válidos. |
| Unix compress (.Z) | 37 | Zero fluxos que passaram por `gzip -t` nas faixas reportadas. O Binwalk atribuiu confiança zero a esses candidatos. |

Dos 1.910 candidatos, 1.904 ficam na região inferida de `MCPU` e seis na de `VCPU`. As cinco amostras de 64 KiB (três em `MCPU`, duas em `VCPU`) ficaram entre 7,996748 e 7,997587 bits de entropia de Shannon por byte. O resultado descreve a distribuição dos bytes amostrados e é compatível com mais de um mecanismo de empacotamento. Formato interno, criptografia, sistema operacional e presença de um executável analisável continuam indeterminados. Janelas sobrepostas cobrem todos os bytes, mas detectores que precisam de contexto maior que a sobreposição podem perder objetos cortados pelas janelas. A validação de GPG e Unix compress foi limitada às faixas sugeridas pelo Binwalk. O teste de zlib usou até 64 KiB de entrada e 1 MiB de saída por candidato.

Artefatos locais ignorados pelo Git em `tools/rea/`: `scan-vupfmt02.py`, `validate-vupfmt02.py` e `vupfmt02-scan.json`. Os scripts foram executados em Ubuntu 24.04 via WSL 2 como `cronos-rea`. A inspeção não executou conteúdo do pacote. O JSON registra as janelas, o SHA-256 e os deslocamentos absolutos dos candidatos.


## Pesquisa documental sobre o sistema operacional — 03/12/2026

**Central instalada.** A cópia do manual do Cronos, impresso FCA 60351682 de novembro de 2023, lista o rádio Uconnect VP2-R entre os equipamentos homologados (p. H-16). O manual Fiat do Cronos 2022 associa o mesmo nome a `00357-17-06164`. A base pública de certificação reproduzida pelo Radar da Telecom identifica esse código como Continental VP2Refresh. São referências da família de hardware. O identificador da unidade instalada no veículo ainda precisa ser conferido. [Manual do Cronos 2023/2024](https://pt.scribd.com/document/736396732/Handbook-Cronos-2023-2024) · [Manual Fiat do Cronos 2022](https://servicos.fiat.com.br/content/dam/fiat/products/handbooks/359/2022/handbook-cronos-2022_2022.pdf#page=274) · [Registro de certificação](https://www.radardatelecom.com/certificacoes/003571706164)

**Hipótese mais provável para VP2-R: Windows CE.** Um desenvolvedor da Continental que trabalhou no subsistema de voz dos projetos Fiat VP2 e VP2 Refresh relata uso direto da API do Windows em WinCE. Outro desenvolvedor da Continental relata trabalho em CarPlay e Android Auto na aplicação Fiat VP2R em Windows. A Microsoft confirma Windows Embedded Automotive no Uconnect de 5 polegadas do Fiat 500L, uma variante relacionada. A versão exata e o sistema em execução na unidade instalada no Cronos 2024 permanecem sem confirmação direta. [Relato de desenvolvimento VP2/VP2 Refresh](https://ro.linkedin.com/in/mihai-halip-312b04206) · [Relato de desenvolvimento Fiat VP2R](https://ro.linkedin.com/in/gabriel-olaru) · [Publicação da Microsoft sobre o 500L](https://news.microsoft.com/it-it/2013/05/26/fiat-migliora-l-esperienza-di-guida-tecnologica-efficiente-ed-economica/)

**Pacote local.** O nome da entrada do ZIP contém `FCA_R1L_AtlMi`. Um boletim da Stellantis documenta a designação R1L para um Uconnect 5 de 8,4 polegadas da Ram 1500. A Stellantis documenta Android para o Uconnect 5 em outras aplicações, como o Jeep Compass. Isso torna Android uma hipótese para a família sugerida pelo nome do pacote, sem confirmar o SO deste arquivo ou ligá-lo ao VP2-R do veículo. [Boletim Stellantis R1L](https://static.nhtsa.gov/odi/tsbs/2025/MC-11017148-0001.pdf#page=1) · [Anúncio Stellantis do Uconnect 5 no Compass](https://www.media.stellantis.com/em-en/jeep/press/new-jeep-compass-born-to-surprise-pr)

**Próxima evidência:** modelo e versão de software exibidos na central instalada, ou código da peça na etiqueta. Com esses dados, verificar a família antes de decidir qual firmware deve servir de referência. Esta etapa foi uma pesquisa de fontes públicas.


## Central-alvo do pacote 00.62.00.23.00 — 03/12/2026

O alvo desta análise é a central à qual se destina o `.swpkg`. O HTML da [página oficial da Fiat Brasil](https://servicos.fiat.com.br/central-de-atualizacoes/central-multimidia.html), consultado com HTTP 200, mostrou que os botões **Toro**, **Fastback** e **Pulse** no passo 2 apontam para a mesma URL no domínio `fca-hub-master-prod.s3.amazonaws.com`. O nome publicado é `FCA_R1L_AtlMi_00.62.00.23.00_838-full-0062002300-user_SEL_SEC_224003-ROW.swpkg`, idêntico ao nome da entrada no ZIP local. Uma consulta HTTP HEAD ao arquivo retornou 403. A consulta não baixou o pacote e a equivalência de hash com o servidor segue sem verificação. A [Fiat Argentina também oferece links específicos para Toro e Pulse](https://servicios.fiat.com.ar/actualizacion-central-multimedia-toro-pulse.html). Os arquivos desses links não foram inspecionados.

A evidência aponta para **Uconnect 5 da família FCA R1-Low, fabricada pela Mitsubishi Electric e baseada em Android**. O [quadro técnico da FCA](https://s3.amazonaws.com/chryslermedia.iconicweb.com/mediasite/specs/uconnect_comparison_chart3hgcvv0omij323tls4d3es8rs6.pdf#page=1) atribui a central Uconnect 5 padrão à Mitsubishi Electric e identifica seu SO como Android. Um [suplemento de homologação da FCA](https://toyota.com.ua/manuals/Proace/2013-2016/radio-equipment-directive2.pdf#page=1) identifica modelos R1LOW da Mitsubishi Electric. O [boletim Stellantis 08-024-23, figura 1](https://static.nhtsa.gov/odi/tsbs/2023/MC-10231805-9999.pdf#page=3) mostra uma unidade FCA R1-Low em Android 8.1.0, kernel 4.4.138-perf+ e build `00.41.00.56.00`. Um [laudo de ensaio da Mitsubishi Electric](https://device.report/m/1725e5da00bd521063a650ae54733298acbc33f6fbe591e7f4b9e290dc3cf328) registra Android 10 em uma variante R1LOW-SB-M. Esses exemplos demonstram que a família usou mais de uma versão de Android.

`00.62.00.23.00` é a versão declarada no manifesto da atualização. A versão Android exata e os formatos dos componentes internos do pacote seguem indeterminados. A hipótese Windows CE documentada na seção anterior diz respeito à família Continental VP2-R. A identificação da central do proprietário deixa de ser requisito para esta investigação documental.


## Segunda varredura com REA e Unblob — 03/12/2026

O REA 7.0.0 chamou o Unblob 26.6.4 em 13 janelas de até 120 MiB com 64 KiB de sobreposição, usando `extract-firmware --max-depth 1 --max-output-bytes 134217728 --max-output-files 128`. A leitura percorreu os 1.617.217.798 bytes da entrada e confirmou os hashes anteriores do `.swpkg` e do ZIP. Cada extração ocorreu em diretório temporário separado. O processo saiu com código 0. Todas as janelas tiveram cobertura parcial, 12 sem publicação de arquivos.

Na quinta janela, o Unblob publicou dois recortes `.unknown` (101.847.223 e 3.509.900 bytes) e uma saída `lz4.uncompressed` vazia. O candidato `lz4_skippable` ficou no deslocamento absoluto 604.901.559 dentro de `MCPU`. A releitura confirmou a marca `0x184D2A59` e o tamanho declarado de 20.471.989 bytes após o cabeçalho de oito bytes. Nenhum cabeçalho LZ4 reconhecido apareceu imediatamente após o fim declarado em 625.373.556. A estrutura de um quadro ignorável permite dados arbitrários e a saída vazia não fornece um componente executável ou decomprimido. A ocorrência isolada não confirma um fluxo LZ4 interno. [Especificação de quadros LZ4](https://github.com/lz4/lz4/blob/dev/doc/lz4_Frame_format.md#skippable-frames)

A busca direta nas mesmas janelas contou zero ocorrências de cabeçalhos Android boot, vendor boot, AVB, sparse e DEX nas variantes testadas, assim como da propriedade literal `ro.build.version.release`. Para Windows CE, procurou o cabeçalho BIN, a marca ROMHDR e o texto Windows CE em ASCII e UTF-16LE. Houve uma ocorrência de `ECEC` em 443.742.242. A palavra little-endian seguinte não é alinhada a quatro bytes e nenhum outro marcador CE buscado apareceu. A sequência isolada não valida uma ROM. [Cabeçalhos de boot Android](https://android.googlesource.com/platform/system/tools/mkbootimg/%2B/d2bb0af5ba6d3198a3e99529c97eda1be0b5a093/include/bootimg/bootimg.h) · [Formato Android sparse](https://android.googlesource.com/platform/system/core/%2B/android-8.1.0_r1/libsparse/sparse_format.h) · [Formato Windows CE BIN](https://srecord.sourceforge.net/reference-1.65.pdf#page=137) · [Estruturas de ROM Windows CE](https://github.com/gweslab/extract-wince-rom)

O Binwalk e o Unblob cobriram toda a entrada nas respectivas varreduras por janelas. Nenhum resultado validou uma imagem de sistema ou um executável para o Ghidra. A associação com Android continua sustentada pela documentação da central-alvo. A versão de Android e a codificação dos membros internos seguem abertas. O script `tools/rea/unblob-vupfmt02.py` e o resultado estruturado `tools/rea/vupfmt02-unblob.json` registram janelas, marcas, hashes de saídas e lacunas. Esses arquivos ficam em pasta ignorada pelo Git.


## Busca por uma segunda versão R1-Low — 03/12/2026

As páginas oficiais de atualização da [Fiat Argentina](https://servicios.fiat.com.ar/actualizacion-central-multimedia-toro-pulse.html) e da [Jeep Argentina](https://www.jeep.com.ar/actualizacion-central-multimedia-renegade-compass.html) encaminham para transferências da Stellantis no WeTransfer. As cinco consultas HTTP retornaram 200, estado `downloadable` e o mesmo tamanho do ZIP já analisado.

| Modelo anunciado | Nome exibido | Tamanho em bytes |
|---|---|---:|
| Toro | `Actualizacion-Fiat-Toro-271123.zip` | 1.617.712.317 |
| Pulse | `Actualizacion-Fiat-Pulse-271123.zip` | 1.617.712.317 |
| Renegade | `Actualizacion-Jeep-Renegade-271123.zip` | 1.617.712.317 |
| Compass | `Actualizacion-Jeep-Compass-271123.zip` | 1.617.712.317 |
| Commander | `Actualizacion-Jeep-Commander-271123.zip` | 1.617.712.317 |

Data no nome e tamanho idênticos são indícios de redistribuição do mesmo ZIP. Como as consultas foram só de metadados, os manifestos internos e a identidade por SHA-256 desses cinco arquivos seguem sem comparação. O HTML da [Jeep Brasil](https://www.jeep.com.br/proprietarios/atualizacao-software-multimidia.html?app=true) aponta para o mesmo `.swpkg` `00.62.00.23.00` encontrado no HTML da [Fiat Brasil](https://servicos.fiat.com.br/central-de-atualizacoes/central-multimidia.html).

Há um [relato com o nome de um pacote anterior `00.45.06.03.00`](https://jeeprenegadeclube.forumeiros.com/t3000-atualizacao-uconnect-multimidia-renegade). A consulta HEAD à URL candidata formada a partir do nome publicado e do domínio oficial retornou 403. O relato é uma pista e o 403 não confirma se o arquivo está hospedado. Nenhum firmware foi baixado nem testado nesta etapa.

A comparação permanece pendente até surgir uma segunda versão de procedência verificável. Retomar a partir do manifesto `VUPFMT02` local de 214 bytes. Registrar versão e hash da segunda amostra e comparar a ordem, o número e os tamanhos dos membros antes de interpretar os blocos.


## Comparação entre as versões 00.45 e 00.62 — 03/12/2026

O proprietário forneceu em Downloads o arquivo `FCA_R1L_AtlMi_00.45.06.03.00_283-full-0045060300-user_SEL_SEC_220903-ROW.swpkg`. Tamanho de 1.566.688.838 bytes e SHA-256 `e6c2e81c4869029a18c6f45bbaf030fc1d7cda75214ea39739c78354eaf3bb3e`. O metadado do Windows registra `mega.nz` como host de download. Nome e tamanho correspondem à descrição do fórum. A origem oficial e a autenticidade dessa cópia seguem sem confirmação.

Os dois manifestos iniciais têm 214 bytes, declaram `VUPFMT02` e listam os mesmos quatro membros na mesma ordem. Em ambos os casos, 214 bytes mais a soma dos tamanhos declarados corresponde exatamente ao tamanho da entrada. Isso reforça a hipótese de blocos contíguos na ordem do manifesto. Os deslocamentos abaixo começam em zero.

| Membro | Bytes na 00.45 | Bytes na 00.62 | Início na 00.45 | Início na 00.62 |
|---|---:|---:|---:|---:|
| `FWEK_M-CPU` | 256 | 256 | 214 | 214 |
| `MCPU` | 1.564.585.760 | 1.615.114.720 | 470 | 470 |
| `FWEK_V-CPU` | 256 | 256 | 1.564.586.230 | 1.615.115.190 |
| `VCPU` | 2.102.352 | 2.102.352 | 1.564.586.486 | 1.615.115.446 |

Toda a diferença de 50.528.960 bytes está no tamanho declarado de `MCPU`. A leitura sequencial de cada entrada até o fim, com SHA-256 incremental nos limites acima, mostrou que os bytes registrados nas duas regiões diferem entre versões. `VCPU` tem o mesmo tamanho nas duas amostras, mas hashes diferentes. Isso comprova diferença dos bytes armazenados, sem esclarecer se o conteúdo interpretado também mudou.

| Região | SHA-256 na 00.45 | SHA-256 na 00.62 |
|---|---|---|
| `MCPU` | `51dc4e6c309cfaa929934caffc97f356e099c5e479f7620da9632ab846bc23f5` | `1973bd80ae5e8f9961af22bceb355e80b57ea56f3825ef031c161aef43c4bfbb` |
| `VCPU` | `0286afce3e229cdef712d5dfc42b546b82930a47b557d04e07f3f54e5d06c4c4` | `fd9e1654ce6e5da0c1dfe686225ee7a9a96f58734ffbf435cd44f1020ed91fc9` |

Foram usados PowerShell e .NET para leitura do arquivo local e da entrada ZIP. Os prefixos de `MCPU` e `VCPU` nas duas versões não corresponderam às marcas testadas de ELF, ZIP, Android boot, Android sparse, Windows CE BIN, gzip ou Zstandard. A leitura terminou no limite previsto, sem bytes excedentes. O teste se limitou aos prefixos, manifestos e hashes. Os arquivos de entrada ficaram em seus locais e foram abertos somente para leitura. Nenhum binário do pacote foi executado.

Próxima checagem proposta: inspecionar isoladamente as duas regiões `VCPU` de 2.102.352 bytes, usando seus limites inferidos como início do arquivo de análise, e verificar se alguma expõe uma estrutura interna consistente. O sistema operacional exato dentro da atualização segue em aberto.


## Inspeção isolada de VCPU — 03/12/2026

Foram copiadas para `firmware/extracted/vcpu-comparison/` somente as regiões de 2.102.352 bytes atribuídas a `VCPU`. As cópias partiram dos deslocamentos 1.564.586.486 na `00.45` e 1.615.115.446 na `00.62`. O SHA-256 de cada cópia coincidiu com o da leitura anterior. Os dois pacotes de entrada foram abertos em modo somente leitura.

| Versão | Candidatos do Binwalk 3.1.0 | Verificações independentes | Unblob 26.6.4 |
|---|---|---|---|
| `00.45.06.03.00` | 1 zlib e 3 GPG | Zero fluxos zlib completos e zero assinaturas interpretáveis | Faixa completa sem classificação, zero arquivos |
| `00.62.00.23.00` | 4 zlib e 2 GPG | Zero fluxos zlib completos e zero assinaturas interpretáveis | Faixa completa sem classificação, zero arquivos |

O REA MCP recebeu cada `VCPU` como entrada independente, com o bloco começando no deslocamento zero. A primeira tentativa do Unblob retornou `EPERM: fchmod` ao publicar no volume Windows montado no WSL. A repetição com destino novo em `/tmp` do Ubuntu terminou para ambos com cobertura parcial e uma lacuna `unclassified-range` de 2.102.352 bytes. As checagens por zlib e GnuPG foram executadas separadamente no WSL. A checagem de GPG testou estrutura e não autentica o pacote.

A comparação com Node.js encontrou 7.991 bytes iguais nas mesmas posições, equivalentes a 0,38010% do total. Nenhum dos 131.397 grupos de 16 bytes alinhados ao início de um bloco reapareceu entre os grupos alinhados do outro. A entropia de Shannon calculada sobre o bloco inteiro foi 7,9999149 bits por byte na `00.45` e 7,9999143 na `00.62`. Esses testes mostram que as representações armazenadas são diferentes e que a distribuição de bytes é quase uniforme. A codificação e a presença de criptografia seguem indeterminadas.

O teste no limite correto de `VCPU` não identificou formato interno ou executável para o Ghidra. Retomar quando houver documentação do empacotamento R1-Low ou um artefato correlato em formato reconhecível.


## Ponto de retomada

1. Usar o pacote como fonte complementar quando houver conteúdo reconhecível que ajude a explicar uma função. A verificação de elegibilidade fica vinculada a uma eventual decisão de instalar a atualização. O [roadmap](../../../../docs/ROADMAP.md) registra o próximo experimento do Cronos OS.
2. Os manifestos de 00.45 e 00.62 foram comparados e as duas regiões VCPU foram inspecionadas separadamente. Buscar documentação ou artefato R1-Low com componentes reconhecíveis para embasar o próximo teste. Manter em aberto a autenticidade da cópia 00.45.
3. Se o erro anterior voltar a ocorrer, registrar o comando, a versão da ferramenta e a mensagem completa no relatório.

## CRONOS-OS-PKG-01 · Pesquisa pública de extratores · 05/12/2026

**Escopo:** `.swpkg` R1-Low `FCA_R1L_AtlMi`, versões `00.45.06.03.00` e `00.62.00.23.00`. **Evidência:** DESCONHECIDO para o codec e a existência de um extrator público aplicável. **Estado:** EM PESQUISA. **Decisão de escopo:** APROVADO para análise offline.

Busca web por `"VUPFMT02"`, `"FWEK_M-CPU"`, `"FWEK_V-CPU"`, `"FCA_R1L_AtlMi"` e combinações de `Uconnect`, `swpkg` e `extraction`. Nenhum resultado consultado demonstrou extração reproduzível desses membros internos. Um boletim de serviço trata da cópia do `.swpkg` extraído do ZIP. Projetos públicos relatam extrações em outras famílias Uconnect, com contêineres diferentes. O resultado se limita aos índices públicos consultados. Nenhum firmware novo foi baixado ou executado. [Boletim de serviço](https://static.nhtsa.gov/odi/tsbs/2024/MC-11005692-0001.pdf#page=5) · [Pesquisa do Uconnect 8.4AN](https://github.com/JEtsKi8271/uconnect-emulator/blob/main/README.md) · [Pesquisa do VP4/RA4](https://github.com/jfhutchi/jeep_uconnect_custom/blob/main/RA4_RESEARCH_HANDOFF_CURRENT_FINDINGS.md)

**Próximo experimento:** comparar metadados e limites repetíveis em amostras da mesma família. Uma hipótese de codec depende de limites sustentados por evidência, documentação ou uma implementação legível obtida por via autorizada. Validar qualquer decodificação por consumo coerente da entrada e estrutura, tamanho ou checksum da saída quando disponíveis.

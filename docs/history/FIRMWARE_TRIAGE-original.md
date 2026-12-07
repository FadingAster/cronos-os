# Cronos OS — triagem do pacote candidato da Uconnect

Registro de 03/12/2026. [Documento mestre](../Cronos-Project.md).

## Arquivo e procedência

| Campo | Observação |
|---|---|
| Caminho relativo a Downloads | `Actualizacion-Fiat-271123.zip` |
| Tamanho | 1.617.712.317 bytes |
| Última modificação observada | 25/11/2026 às 15:26:11 UTC |
| SHA-256 do ZIP | `6703ccebcfe9f836f160d2d2c7e69e96f3ca9ef3ea6ee2b2e19d63f1ca5561f1` |
| Procedência | O metadado local Zone.Identifier registra o host postventa-stellantis.wetransfer.com. O link específico, a autenticidade e o vínculo com a central do veículo seguem pendentes. |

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

## Ponto de retomada

1. Conferir a versão instalada na tela de informações da Uconnect e, se necessário, o part number. Cruzar com a elegibilidade oficial do pacote para a unidade.
2. Procurar documentação do formato declarado para interpretar o manifesto e verificar se há conteúdo reconhecível com leitura estática. Usar Ghidra após identificar um binário e validar a inicialização da ferramenta.
3. Se o erro anterior voltar a ocorrer, registrar o comando, a versão da ferramenta e a mensagem completa no relatório.

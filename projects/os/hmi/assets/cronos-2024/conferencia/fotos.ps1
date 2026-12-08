<#
.SYNOPSIS
    Fotos padronizadas de um mestre do Cronos e, opcionalmente, o painel de antes e depois.

.DESCRIPTION
    Roda conferencia/fotos.py no Blender portátil em segundo plano (-b --factory-startup), sem
    salvar o .blend. Com -Antes, roda também conferencia/painel.py entre a pasta indicada e a
    pasta nova, e grava o resultado em <Saida>/painel.

    Os caminhos podem ser relativos à pasta atual. O script os converte em absolutos, porque o
    Blender não abre imagens por caminho relativo. Os registros do Blender ficam em
    <Saida>/fotos.log e <Saida>/painel.log.

.PARAMETER Mestre
    Arquivo .blend a fotografar, por exemplo tools/blender/<frente>/revisao/cronos-2024.blend.

.PARAMETER Saida
    Pasta das fotos. Outra rodada do mesmo mestre na mesma pasta acrescenta vistas ao fotos.json.

.PARAMETER Antes
    Pasta de fotos de outro mestre, gerada com as mesmas vistas, modos e -Rapido.

.PARAMETER Vistas
    'conferencia' (padrão: conjunto de revisão), 'todas', ou nomes separados por vírgula.
    Use -Listar para ver os nomes.

.PARAMETER Modo
    estudio, rasante, zebra, lista separada por vírgula, ou todos. Padrão: estudio,rasante.
    A luz rasante mostra vincos, linha de caráter e relevos que a luz de estúdio esconde.

.PARAMETER Fotos
    Fotos reais de perfil para sobrepor: 826312,viasul,my26 (padrão) ou nenhuma.

.PARAMETER Rapido
    Metade da resolução e 8 amostras. Use nas rodadas de trabalho; nas de entrega, não.

.PARAMETER Listar
    Mostra as vistas disponíveis e sai.

.EXAMPLE
    # Fotos rápidas do mestre em trabalho, com antes e depois contra a revisão anterior
    .\projects\os\hmi\assets\cronos-2024\conferencia\fotos.ps1 `
        -Mestre tools\blender\cronos-v5-linha-carater\revisao\cronos-2024.blend `
        -Saida tools\blender\cronos-v5-linha-carater\conferencia\fotos `
        -Antes tools\blender\cronos-v5-paralamas\conferencia\fotos -Rapido
#>
param(
    [string] $Mestre,
    [string] $Saida,
    [string] $Antes = '',
    [string] $Vistas = 'conferencia',
    [string] $Modo = 'estudio,rasante',
    [string] $Fotos = '826312,viasul,my26',
    [switch] $Rapido,
    [int] $Amostras = 32,
    [switch] $Listar
)

$ErrorActionPreference = 'Stop'
$CONJUNTO = 'perfil-esq,perfil-dir,topo,frente,traseira,dianteira-34,traseira-34,linha-carater,roda-dianteira,roda-traseira,paralama-dianteiro,paralama-traseiro'

$raiz = (Resolve-Path (Join-Path $PSScriptRoot '..\..\..\..\..\..')).Path
$blender = Join-Path $raiz 'tools\blender\blender-4.5.17-windows-x64\blender.exe'
if (-not (Test-Path $blender)) { throw "Blender portátil não encontrado: $blender" }

function Get-CaminhoAbsoluto([string] $caminho) {
    if ([IO.Path]::IsPathRooted($caminho)) { return [IO.Path]::GetFullPath($caminho) }
    return [IO.Path]::GetFullPath((Join-Path (Get-Location).Path $caminho))
}

function Invoke-Blender([string[]] $argumentos, [string] $registro) {
    # Saída do Blender em UTF-8 no registro; stderr junto, sem virar erro do PowerShell.
    $eap = $ErrorActionPreference
    $ErrorActionPreference = 'Continue'
    $codificacao = $null
    try { $codificacao = [Console]::OutputEncoding; [Console]::OutputEncoding = [Text.Encoding]::UTF8 } catch {}
    try {
        & $blender @argumentos 2>&1 | ForEach-Object { "$_" } | Out-File -FilePath $registro -Encoding utf8
        $codigo = $LASTEXITCODE
    } finally {
        $ErrorActionPreference = $eap
        if ($codificacao) { try { [Console]::OutputEncoding = $codificacao } catch {} }
    }
    Select-String -Path $registro -Pattern 'FOTO_OK|FOTOS_FIM|PAINEL_OK|PAINEL_FIM|AVISO|VISTAS|Traceback|Error|desconhecid' |
        ForEach-Object { Write-Host ('  ' + $_.Line) }
    return $codigo
}

if ($Listar) {
    $registro = Join-Path ([IO.Path]::GetTempPath()) 'cronos-fotos-listar.log'
    $null = Invoke-Blender @('-b', '--factory-startup', '--python-exit-code', '1',
                             '--python', (Join-Path $PSScriptRoot 'fotos.py'), '--', '.', '--listar') $registro
    Write-Host "Conjunto 'conferencia': $CONJUNTO"
    exit 0
}
if (-not $Mestre -or -not $Saida) { throw 'Informe -Mestre e -Saida (ou use -Listar).' }

$Mestre = Get-CaminhoAbsoluto $Mestre
if (-not (Test-Path $Mestre)) { throw "Mestre não encontrado: $Mestre" }
$Saida = Get-CaminhoAbsoluto $Saida
New-Item -ItemType Directory -Force -Path $Saida | Out-Null

$sha = (Get-FileHash -Algorithm SHA256 -Path $Mestre).Hash.ToLower()
Write-Host "Mestre: $Mestre"
Write-Host "SHA-256: $sha"

$argumentos = @('-b', '--factory-startup', $Mestre, '--python-exit-code', '1',
                '--python', (Join-Path $PSScriptRoot 'fotos.py'), '--', $Saida,
                '--modo', $Modo, '--fotos', $Fotos, '--amostras', "$Amostras")
if ($Vistas -eq 'conferencia') { $argumentos += @('--vistas', $CONJUNTO) }
elseif ($Vistas -ne 'todas') { $argumentos += @('--vistas', $Vistas) }
if ($Rapido) { $argumentos += '--rapido' }

$inicio = Get-Date
Write-Host "Fotos em $Saida ..."
$codigo = Invoke-Blender $argumentos (Join-Path $Saida 'fotos.log')
if ($codigo -ne 0) { throw "fotos.py falhou (código $codigo). Veja $(Join-Path $Saida 'fotos.log')" }
Write-Host ("Fotos prontas em {0:N0} s." -f ((Get-Date) - $inicio).TotalSeconds)

if ($Antes) {
    $Antes = Get-CaminhoAbsoluto $Antes
    if (-not (Test-Path (Join-Path $Antes 'fotos.json'))) { throw "Sem fotos.json em $Antes" }
    $painel = Join-Path $Saida 'painel'
    $argumentos = @('-b', '--factory-startup', '--python-exit-code', '1',
                    '--python', (Join-Path $PSScriptRoot 'painel.py'), '--', $Antes, $Saida, $painel)
    $codigo = Invoke-Blender $argumentos (Join-Path $Saida 'painel.log')
    if ($codigo -ne 0) { throw "painel.py falhou (código $codigo). Veja $(Join-Path $Saida 'painel.log')" }
    Write-Host "Painel: $(Join-Path $painel 'painel.md')"
}
exit 0

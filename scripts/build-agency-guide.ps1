param(
    [string]$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path,
    [string]$OutputPath = (Join-Path (Resolve-Path (Join-Path $PSScriptRoot "..")).Path "GUIA-AGENCIA-CLAUDE-PTBR.md")
)

$ErrorActionPreference = "Stop"

$divisionConfig = @(
    @{ Folder = "engineering"; Title = "Engineering"; Pt = "Engenharia"; Focus = "cria, refatora, escala, protege e opera software" },
    @{ Folder = "design"; Title = "Design"; Pt = "Design"; Focus = "pesquisa, interface, marca e experiência do usuário" },
    @{ Folder = "paid-media"; Title = "Paid Media"; Pt = "Mídia Paga"; Focus = "planeja campanhas, tracking, mídia e performance" },
    @{ Folder = "sales"; Title = "Sales"; Pt = "Vendas"; Focus = "prospecção, discovery, proposta, forecast e expansão" },
    @{ Folder = "marketing"; Title = "Marketing"; Pt = "Marketing"; Focus = "conteúdo, crescimento, social, SEO e canais" },
    @{ Folder = "product"; Title = "Product"; Pt = "Produto"; Focus = "priorização, tendências, feedback e estratégia de produto" },
    @{ Folder = "project-management"; Title = "Project Management"; Pt = "Gestão de Projetos"; Focus = "orquestra entregas, escopo, cronograma e operação" },
    @{ Folder = "testing"; Title = "Testing"; Pt = "Qualidade e Testes"; Focus = "valida qualidade, evidência, performance e acessibilidade" },
    @{ Folder = "support"; Title = "Support"; Pt = "Suporte"; Focus = "operações, compliance, indicadores e comunicação executiva" },
    @{ Folder = "spatial-computing"; Title = "Spatial Computing"; Pt = "Computação Espacial"; Focus = "XR, visionOS, Metal e experiências imersivas" },
    @{ Folder = "specialized"; Title = "Specialized"; Pt = "Especializados"; Focus = "casos raros, orquestração e domínios muito específicos" },
    @{ Folder = "game-development"; Title = "Game Development"; Pt = "Desenvolvimento de Jogos"; Focus = "game design, engines, shaders, multiplayer e áudio" },
    @{ Folder = "academic"; Title = "Academic"; Pt = "Acadêmico"; Focus = "análise histórica, geográfica, psicológica e narratológica" }
)

function Get-Frontmatter {
    param([string]$Path)

    $lines = Get-Content -Path $Path -Encoding UTF8
    if ($lines.Count -lt 3 -or $lines[0] -ne "---") {
        return $null
    }

    $endIndex = -1
    for ($i = 1; $i -lt $lines.Count; $i++) {
        if ($lines[$i] -eq "---") {
            $endIndex = $i
            break
        }
    }

    if ($endIndex -lt 0) {
        return $null
    }

    $data = @{}
    for ($i = 1; $i -lt $endIndex; $i++) {
        if ($lines[$i] -match "^(?<key>[A-Za-z0-9_-]+):\s*(?<value>.*)$") {
            $data[$matches["key"]] = $matches["value"].Trim()
        }
    }

    return $data
}

function Get-RelativeRepoPath {
    param(
        [string]$BasePath,
        [string]$FullPath
    )

    $normalizedBase = ([IO.Path]::GetFullPath($BasePath)).TrimEnd("\")
    $normalizedFull = [IO.Path]::GetFullPath($FullPath)

    if ($normalizedFull.StartsWith($normalizedBase, [System.StringComparison]::OrdinalIgnoreCase)) {
        return $normalizedFull.Substring($normalizedBase.Length).TrimStart("\").Replace("\", "/")
    }

    return $normalizedFull.Replace("\", "/")
}

function Escape-Pipes {
    param([string]$Text)

    if ($null -eq $Text) {
        return ""
    }

    return ($Text -replace "\|", "\\|")
}

$agents = @()

foreach ($division in $divisionConfig) {
    $folderPath = Join-Path $RepoRoot $division.Folder
    if (-not (Test-Path $folderPath)) {
        continue
    }

    Get-ChildItem -Path $folderPath -Filter *.md -File -Recurse |
        Sort-Object FullName |
        ForEach-Object {
            $frontmatter = Get-Frontmatter -Path $_.FullName
            if ($null -ne $frontmatter) {
                $agents += [PSCustomObject]@{
                    DivisionFolder = $division.Folder
                    DivisionTitle  = $division.Title
                    DivisionPt     = $division.Pt
                    DivisionFocus  = $division.Focus
                    Name           = $frontmatter["name"]
                    Description    = $frontmatter["description"]
                    RelativePath   = Get-RelativeRepoPath -BasePath $RepoRoot -FullPath $_.FullName
                    FileName       = $_.Name
                }
            }
        }
}

$totalAgents = $agents.Count
$divisionCounts = $agents |
    Group-Object DivisionFolder |
    ForEach-Object {
        $sample = $_.Group[0]
        [PSCustomObject]@{
            Folder = $_.Name
            Pt = $sample.DivisionPt
            Title = $sample.DivisionTitle
            Focus = $sample.DivisionFocus
            Count = $_.Count
        }
    } |
    Sort-Object {
        [array]::IndexOf(($divisionConfig | ForEach-Object { $_.Folder }), $_.Folder)
    }

$lines = New-Object System.Collections.Generic.List[string]

$lines.Add('# Guia Pratico da Agency para Claude')
$lines.Add("")
$lines.Add('> Guia em PT-BR para a instalacao local, uso diario e entendimento do catalogo completo de agentes do projeto `agency-agents`.')
$lines.Add("")
$lines.Add('## O que e este projeto')
$lines.Add("")
$lines.Add('`agency-agents` nao e um programa unico com interface propria. Ele e uma biblioteca de subagentes em Markdown com frontmatter YAML, feita para o `Claude Code` carregar como especialistas reutilizaveis.')
$lines.Add("")
$lines.Add('Na pratica, isso te entrega uma agencia inteira dentro do Claude:')
$lines.Add('- Um agente lider para orquestrar times (`Agents Orchestrator`).')
$lines.Add('- Especialistas por funcao: engenharia, design, marketing, vendas, produto, testes, suporte e nichos mais tecnicos.')
$lines.Add('- Um estilo de trabalho orientado a entregaveis, qualidade, handoff e pipelines NEXUS.')
$lines.Add("")
$lines.Add('## Como ficou instalado no seu computador')
$lines.Add("")
$lines.Add('- Repositorio local: `D:\programs\Agencia de Agentes`')
$lines.Add('- Claude Code: `C:\Users\rodri\.local\bin\claude.exe`')
$lines.Add('- Agentes globais do Claude: `C:\Users\rodri\.claude\agents`')
$lines.Add('- Painel visual: `D:\programs\Agencia de Agentes\Abrir-Painel-Agencia.bat`')
$lines.Add('- Total desta versao do repositorio: **' + $totalAgents + ' agentes**')
$lines.Add("")
$lines.Add('Esses agentes ficaram em nivel de usuario, entao podem ser chamados em qualquer projeto seu no Claude Code, sem precisar reinstalar por projeto.')
$lines.Add("")
$lines.Add('## Como usar no dia a dia')
$lines.Add("")
$lines.Add('Primeira escolha recomendada para uso pratico:')
$lines.Add('1. De duplo clique em `Abrir-Painel-Agencia.bat`.')
$lines.Add('2. O painel visual abre no navegador.')
$lines.Add('3. Escolha a pasta do projeto.')
$lines.Add('4. Escolha o agente.')
$lines.Add('5. Clique em `Abrir Claude no terminal` ou `Consulta rapida na tela`.')
$lines.Add("")
$lines.Add('Fluxo recomendado:')
$lines.Add('1. Abra o projeto no terminal.')
$lines.Add('2. Rode `claude`.')
$lines.Add('3. Chame um especialista pelo nome oficial do agente.')
$lines.Add('4. Para tarefas maiores, use um lider e depois puxe QA.')
$lines.Add("")
$lines.Add('Prompts curtos que funcionam bem:')
$lines.Add('- `Use Frontend Developer para implementar esta tela em React com foco em acessibilidade.`')
$lines.Add('- `Use Backend Architect para revisar esta API e propor a melhor modelagem.`')
$lines.Add('- `Use Senior Project Manager para quebrar esta demanda em tarefas executaveis.`')
$lines.Add('- `Use Reality Checker para validar se esta entrega esta pronta para producao.`')
$lines.Add('- `Activate Agents Orchestrator in NEXUS-Sprint mode para conduzir esta feature de ponta a ponta.`')
$lines.Add("")
$lines.Add('Regra pratica de uso:')
$lines.Add('- Tarefa pequena: 1 agente especialista.')
$lines.Add('- Tarefa media: 1 agente executor + 1 agente de QA.')
$lines.Add('- Projeto grande: `Agents Orchestrator` + stack de especialistas por fase.')
$lines.Add("")
$lines.Add('## Onde isso fica pratico na sua usabilidade')
$lines.Add("")
$lines.Add('- Os agentes estao em `~/.claude/agents`, entao viraram repertorio global do seu Claude Code.')
$lines.Add('- O repositorio local deve continuar em `D:\programs\Agencia de Agentes`, porque ele vira sua base de atualizacao e documentacao.')
$lines.Add('- O jeito mais amigavel de usar e abrir `Abrir-Painel-Agencia.bat`, que sobe uma interface local em `http://127.0.0.1:8765`.')
$lines.Add('- Para atualizar com um clique no Windows, use `Atualizar-Agencia-Claude.bat` na raiz do repositorio.')
$lines.Add('- Se quiser fechar a interface visual, use `Parar-Painel-Agencia.bat`.')
$lines.Add('- Para trabalhos complexos, comece por `Agents Orchestrator`, `Senior Project Manager`, `Frontend Developer`/`Backend Architect`, `Evidence Collector` e `Reality Checker`.')
$lines.Add("")
$lines.Add('## Rotina diaria sugerida')
$lines.Add("")
$lines.Add('### Desenvolvimento de software')
$lines.Add('- Planejamento: `Senior Project Manager` ou `Project Shepherd`')
$lines.Add('- Arquitetura: `Software Architect`, `Backend Architect`, `UX Architect`')
$lines.Add('- Implementacao: `Frontend Developer`, `Senior Developer`, `AI Engineer`, `Mobile App Builder`')
$lines.Add('- QA: `Evidence Collector`, `API Tester`, `Performance Benchmarker`, `Accessibility Auditor`, `Reality Checker`')
$lines.Add("")
$lines.Add('### Conteudo, crescimento e campanhas')
$lines.Add('- Estrategia: `Growth Hacker`, `Social Media Strategist`, `PPC Campaign Strategist`')
$lines.Add('- Producao: `Content Creator`, `LinkedIn Content Creator`, `Instagram Curator`, `Short-Video Editing Coach`')
$lines.Add('- Analise e blindagem: `Analytics Reporter`, `AI Citation Strategist`, `Brand Guardian`')
$lines.Add("")
$lines.Add('### Operacao e negocio')
$lines.Add('- Vendas: `Outbound Strategist`, `Discovery Coach`, `Deal Strategist`, `Proposal Strategist`')
$lines.Add('- Produto: `Product Manager`, `Trend Researcher`, `Feedback Synthesizer`, `Sprint Prioritizer`')
$lines.Add('- Operacao: `Studio Operations`, `Infrastructure Maintainer`, `Finance Tracker`, `Executive Summary Generator`')
$lines.Add("")
$lines.Add('## Estrutura da agencia')
$lines.Add("")
$lines.Add('| Divisao | Foco | Quantidade |')
$lines.Add('| --- | --- | ---: |')
foreach ($division in $divisionCounts) {
    $lines.Add("| $($division.Pt) | $(Escape-Pipes $division.Focus) | $($division.Count) |")
}
$lines.Add("")
$lines.Add('## Como pensar a agencia inteira')
$lines.Add("")
$lines.Add('- `Agents Orchestrator` e o diretor de operacoes da agencia.')
$lines.Add('- `NEXUS` e a metodologia de pipeline multiagente do projeto.')
$lines.Add('- Os agentes nao substituem seu julgamento; eles especializam o contexto para cada tipo de trabalho.')
$lines.Add('- O melhor uso nao e chamar 20 agentes por padrao, e sim escolher poucos agentes certos por etapa.')
$lines.Add("")
$lines.Add('## Catalogo completo de agentes')
$lines.Add("")
$lines.Add('Abaixo esta o roster completo desta versao do repositorio. Use o nome oficial do agente exatamente como aparece na coluna `Agente`.')
$lines.Add("")

foreach ($division in $divisionConfig) {
    $divisionAgents = $agents | Where-Object { $_.DivisionFolder -eq $division.Folder } | Sort-Object Name
    if ($divisionAgents.Count -eq 0) {
        continue
    }

    $lines.Add("### $($division.Pt) ($($divisionAgents.Count))")
    $lines.Add("")
    $lines.Add('| Agente | O que faz | Arquivo |')
    $lines.Add('| --- | --- | --- |')
    foreach ($agent in $divisionAgents) {
        $lines.Add('| ' + (Escape-Pipes $agent.Name) + ' | ' + (Escape-Pipes $agent.Description) + ' | `' + (Escape-Pipes $agent.RelativePath) + '` |')
    }
    $lines.Add("")
}

$lines.Add('## Primeiros comandos uteis')
$lines.Add("")
$lines.Add('- `claude` -> abre uma sessao interativa no projeto atual')
$lines.Add('- `claude -p "explique esta pasta"` -> pergunta unica e sai')
$lines.Add('- `claude -c` -> continua a conversa mais recente no diretorio atual')
$lines.Add('- `claude commit` -> pede ao Claude para montar um commit')
$lines.Add("")
$lines.Add('## Observacao importante')
$lines.Add("")
$lines.Add('Se for a primeira vez usando o `Claude Code` CLI, ainda pode ser necessario fazer login manual com `claude` e depois `/login`. A instalacao local dos agentes ja esta pronta; esse login so autentica sua conta.')

$utf8WithBom = New-Object System.Text.UTF8Encoding($true)
[System.IO.File]::WriteAllLines($OutputPath, $lines, $utf8WithBom)

Write-Output "guide_path=$OutputPath"
Write-Output "guide_agents=$totalAgents"

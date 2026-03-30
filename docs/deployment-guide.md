# Guia de ImplementaÃ§Ã£o 24/7 (AgÃªncia de Agentes)

Para deixar os agentes rodando "24/7", vocÃª precisa de um **Loop de OrquestraÃ§Ã£o** que chame o CLI do Claude de forma programÃ¡tica.

## 1. Requisitos
- **Hospedagem**: Um servidor Windows (VPS) ou PC que fique ligado 24h.
- **Node.js**: Instalado para usar o PM2.
- **PM2**: O gerenciador de processos padrÃ£o para manter scripts vivos.
  ```powershell
  npm install pm2 -g
  ```
- **Claude Code CLI**: JÃ¡ deve estar configurado e logado (`claude login`).

## 2. EstratÃ©gia: O Loop de OrquestraÃ§Ã£o
Em vez de usar o Claude manualmente, criamos um script (PowerShell ou Bash) que:
1. Verifica se hÃ¡ novas tarefas em um arquivo (ex: `tasks.md`).
2. Chama o agente orquestrador: `claude -p "Use Agents Orchestrator para processar as tarefas em tasks.md"`.
3. Aguarda a conclusÃ£o e repete o ciclo (ex: a cada 1 hora).

## 3. Exemplo PrÃ¡tico (PowerShell)
Arquivo: `scripts/autonomous-loop.ps1`

```powershell
$interval = 3600 # 1 hora em segundos

while($true) {
    Write-Host "Iniciando ciclo de orquestraÃ§Ã£o: $(Get-Date)"
    
    # Chama o Claude no modo prompt (-p) para rodar o orquestrador
    # O orquestrador vai ler o tasklist e delegar para os especialistas
    claude -p "Use Agents Orchestrator para revisar o status do projeto e executar a prÃ³xima tarefa pendente no task-list. Garanta que o QA valide antes de terminar."
    
    Write-Host "Ciclo concluÃ­do. Aguardando $($interval/60) minutos..."
    Start-Sleep -Seconds $interval
}
```

## 4. Colocando para Rodar 24/7 com PM2
O PM2 garante que o script reinicie se houver erro e inicie junto com o sistema.

```powershell
# Iniciar o loop
pm2 start scripts/autonomous-loop.ps1 --name "agencia-agents-247"

# Salvar a lista de processos para o boot
pm2 save
```

## 5. Como os agentes interagem?
Para que isso funcione sem sua intervenÃ§Ã£o, os agentes devem usar a prÃ³pria infraestrutura da AgÃªncia:
- **Agents Orchestrator**: LÃª o arquivo `project-tasks/tasklist.md`.
- **Especialistas**: Executam o cÃ³digo e salvam o progresso em arquivos.
- **Reality Checker**: Valida e marca como concluÃ­do.

Se o arquivo `tasklist.md` tiver novas linhas, o loop seguinte irÃ¡ pegÃ¡-las automaticamente.

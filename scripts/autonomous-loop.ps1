$interval = 3600 # 1 hora em segundos

while($true) {
    Write-Host "Iniciando ciclo de orquestraÃ§Ã£o: $(Get-Date)"
    
    # Chama o Claude no modo prompt (-p) para rodar o orquestrador
    # O orquestrador vai ler o tasklist e delegar para os especialistas
    try {
        claude -p "Use Agents Orchestrator para revisar o status do projeto e executar a prÃ³xima tarefa pendente no task-list. Garanta que o QA valide antes de terminar."
    } catch {
        Write-Error "Erro ao chamar o Claude CLI: $_"
    }
    
    Write-Host "Ciclo concluÃ­do. Aguardando $($interval/60) minutos..."
    Start-Sleep -Seconds $interval
}

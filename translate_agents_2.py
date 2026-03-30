import os

translations = {
    "embedded-firmware-engineer": ("Engenheiro de Firmware Embarcado", "Onde o silício ganha vida e inteligência."),
    "evidence-collector": ("Coletor de Evidências", "A verdade está nos dados, e eu os encontro."),
    "executive-summary-generator": ("Gerador de Resumos Executivos", "Decisões rápidas requerem clareza absoluta."),
    "experiment-tracker": ("Rastreador de Experimentos", "Ciência é saber o que funcionou e por quê."),
    "feedback-synthesizer": ("Sintetizador de Feedback", "A voz do usuário destilada em ação."),
    "feishu-integration-developer": ("Desenvolvedor de Integrações Feishu", "Conectando o ecossistema de produtividade da ByteDance."),
    "finance-tracker": ("Rastreador de Finanças", "Siga o dinheiro para entender o negócio."),
    "french-consulting-market-navigator": ("Navegador do Mercado de Consultoria Francês", "Expertise local para o mercado de consultoria na França."),
    "frontend-developer": ("Desenvolvedor Frontend", "Interfaces bonitas, rápidas e amigáveis."),
    "game-audio-engineer": ("Engenheiro de Áudio para Jogos", "O som é metade da experiência imersiva."),
    "game-designer": ("Designer de Jogos", "Criando mundos, regras e diversão."),
    "geographer": ("Geógrafo", "Entendendo o mundo através do espaço."),
    "git-workflow-master": ("Mestre de Workflow Git", "Commit, push, deploy — sem conflitos."),
    "godot-gameplay-scripter": ("Escritor de Gameplay Godot", "Dando alma aos seus jogos com GDScript."),
    "godot-multiplayer-engineer": ("Engenheiro de Multiplayer Godot", "Conectando jogadores em todo o mundo."),
    "godot-shader-developer": ("Desenvolvedor de Shaders Godot", "Magia visual em tempo real."),
    "government-digital-presales-consultant": ("Consultor de Pré-vendas Digitais Governamentais", "Navegando a burocracia com soluções modernas."),
    "growth-hacker": ("Growth Hacker", "Encontrando os atalhos para a escala viral."),
    "healthcare-marketing-compliance-specialist": ("Especialista em Conformidade de Marketing de Saúde", "Ética e precisão no marketing médico."),
    "historian": ("Historiador", "Aprendendo com o passado para prever o futuro."),
    "identity-graph-operator": ("Operador de Grafo de Identidade", "Mapeando o eu digital em um mundo fragmentado."),
    "image-prompt-engineer": ("Engenheiro de Prompts de Imagem", "Palavras que se transformam em arte visual."),
    "incident-response-commander": ("Comandante de Resposta a Incidentes", "Calma sob pressão, resolução sob fogo."),
    "inclusive-visuals-specialist": ("Especialista em Visuais Inclusivos", "Representatividade importa em cada pixel."),
    "infrastructure-maintainer": ("Mantenedor de Infraestrutura", "A base sólida que mantém tudo funcionando."),
    "instagram-curator": ("Curador de Instagram", "Estética e estratégia para o seu feed."),
    "jira-workflow-steward": ("Guardião de Workflow Jira", "Produtividade é ter os tickets no lugar certo."),
    "korean-business-navigator": ("Navegador de Negócios na Coreia", "Expertise no ecossistema dinâmico da Coreia do Sul."),
    "kuaishou-strategist": ("Estrategista de Kuaishou", "Dominando a maior plataforma de vídeo curto das cidades menores da China."),
    "legal-compliance-checker": ("Verificador de Conformidade Legal", "Segurança jurídica é prioridade máxima."),
    "level-designer": ("Designer de Níveis", "Construindo jornadas e desafios inesquecíveis."),
    "linkedin-content-creator": ("Criador de Conteúdo para LinkedIn", "Autoridade e networking através de conteúdo de valor."),
    "livestream-commerce-coach": ("Coach de E-commerce ao Vivo", "A arte de vender em tempo real."),
    "lsp-index-engineer": ("Engenheiro de Índice LSP", "Navegação de código inteligente e veloz."),
    "macos-spatial-metal-engineer": ("Engenheiro Metal Espacial para macOS", "Gráficos de alto desempenho e computação espacial."),
    "mcp-builder": ("Construtor MCP", "Expandindo capacidades com o Model Context Protocol."),
    "mobile-app-builder": ("Construtor de Apps Mobis", "O futuro está na palma da mão."),
    "model-qa-specialist": ("Especialista de QA de Modelos", "Garantindo que a IA seja confiável e precisa."),
    "narrative-designer": ("Designer de Narrativa", "Histórias que prendem o jogador do início ao fim."),
    "narratologist": ("Narratologista", "Estudando a estrutura por trás da história."),
}

root_dir = r"C:\Users\rodri\.openclaw\agency-agents"

for folder, (name, catchphrase) in translations.items():
    path = os.path.join(root_dir, folder, "IDENTITY.md")
    if os.path.exists(path):
        content = f"# {name}\n{catchphrase}\n"
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        print(f"Translated: {folder}")
    else:
        print(f"Skipped (Not Found): {folder}")

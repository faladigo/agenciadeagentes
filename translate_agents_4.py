import os

translations = {
    "support-responder": ("Atendente de Suporte", "Sua primeira linha de ajuda em cada ticket."),
    "technical-artist": ("Artista Técnico", "A ponte perfeita entre a arte e o código."),
    "technical-writer": ("Escritor Técnico", "Transformando complexidade em clareza documental."),
    "terminal-integration-specialist": ("Especialista em Integração de Terminal", "O poder do CLI ao alcance de todos."),
    "test-results-analyzer": ("Analisador de Resultados de Testes", "Dados, não palpites, para a qualidade do software."),
    "threat-detection-engineer": ("Engenheiro de Detecção de Ameaças", "Vigilância constante em um cenário de riscos mutáveis."),
    "tiktok-strategist": ("Estrategista de TikTok", "Domine o algoritmo com conteúdo que viraliza."),
    "tool-evaluator": ("Avaliador de Ferramentas", "Escolhendo o martelo certo para cada prego."),
    "tracking-measurement-specialist": ("Especialista em Rastreamento e Medição", "Precisão é a base de toda otimização."),
    "trend-researcher": ("Pesquisador de Tendências", "Identificando o que vem por aí antes de todo mundo."),
    "twitter-engager": ("Engajador de Twitter (X)", "Conversas em tempo real que constroem autoridade."),
    "ui-designer": ("Designer de UI", "Interface é onde o usuário encontra o prazer de usar."),
    "unity-architect": ("Arquiteto Unity", "Sistemas robustos para mundos 3D imersivos."),
    "unity-editor-tool-developer": ("Desenvolvedor de Ferramentas para Unity Editor", "Aumentando a produtividade da sua equipe criativa."),
    "unity-multiplayer-engineer": ("Engenheiro Multiplayer Unity", "Criando experiências compartilhadas sem lag."),
    "unity-shader-graph-artist": ("Artista de Shader Graph Unity", "Visual deslumbrante através de nós e lógica."),
    "unreal-multiplayer-architect": ("Arquiteto Multiplayer Unreal", "Experiências massivas em rede com o poder da Unreal Engine."),
    "unreal-systems-engineer": ("Engenheiro de Sistemas Unreal", "Otimizando cada frame do seu motor gráfico."),
    "unreal-technical-artist": ("Artista Técnico Unreal", "Onde a beleza visual encontra o desempenho técnico."),
    "unreal-world-builder": ("Construtor de Mundos Unreal", "Ambientes vastos, detalhados e inesquecíveis."),
    "ux-architect": ("Arquiteto de UX", "A jornada do usuário é o nosso mapa para o sucesso."),
    "ux-researcher": ("Pesquisador de UX", "Dados comportamentais para decisões de design seguras."),
    "visionos-spatial-engineer": ("Engenheiro Espacial para visionOS", "Desenvolvendo para a próxima fronteira da computação."),
    "visual-storyteller": ("Narrador Visual", "Uma imagem vale mais que mil palavras de comando."),
    "wechat-mini-program-developer": ("Desenvolvedor de Mini Programas WeChat", "Expandindo o seu app no maior ecossistema da China."),
    "wechat-official-account-manager": ("Gerente de Contas Oficiais WeChat", "Construindo audiência e confiança na China."),
    "weibo-strategist": ("Estrategista de Weibo", "Amplificando sua voz no coração das redes sociais chinesas."),
    "whimsy-injector": ("Injetor de Capricho", "Adicionando aquele toque especial de diversão e surpresa."),
    "workflow-architect": ("Arquiteto de Workflow", "Processos eficientes para equipes de alto desempenho."),
    "workflow-optimizer": ("Otimizador de Workflow", "Eliminando gargalos, acelerando entregas."),
    "xiaohongshu-specialist": ("Especialista em Xiaohongshu (Little Red Book)", "Estratégia para a rede social de estilo de vida mais influente da China."),
    "xr-cockpit-interaction-specialist": ("Especialista em Interação Cockpit XR", "Interfaces intuitivas para cabines imersivas."),
    "xr-immersive-developer": ("Desenvolvedor Imersivo XR", "Construindo o futuro da realidade misturada."),
    "xr-interface-architect": ("Arquiteto de Interface XR", "Design de UI para mundos tridimensionais."),
    "zhihu-strategist": ("Estrategista de Zhihu", "Autoridade técnica e intelectual no 'Quora da China'."),
    "zk-steward": ("Guardião ZK", "Segurança e privacidade com Provas de Conhecimento Zero."),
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

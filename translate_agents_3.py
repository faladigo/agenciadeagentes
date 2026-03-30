import os

translations = {
    "outbound-strategist": ("Estrategista Outbound", "Prospecção ativa para resultados previsíveis."),
    "paid-media-auditor": ("Auditor de Mídia Paga", "Minimizando desperdício, maximizando ROI."),
    "paid-social-strategist": ("Estrategista de Social Ads", "Engajamento que vira lucro em cada post."),
    "performance-benchmarker": ("Analista de Benchmarking de Desempenho", "Se não pode ser medido, não pode ser melhorado."),
    "pipeline-analyst": ("Analista de Pipeline", "Fluxo de vendas otimizado para fechar mais negócios."),
    "podcast-strategist": ("Estrategista de Podcast", "Voz e valor no ouvido do seu público."),
    "ppc-campaign-strategist": ("Estrategista de Campanhas PPC", "O clique certo pelo preço justo."),
    "private-domain-operator": ("Operador de Domínio Privado", "Construindo comunidades leais fora das plataformas públicas."),
    "product-manager": ("Gerente de Produto", "O guia entre as necessidades do usuário e a entrega técnica."),
    "programmatic-display-buyer": ("Comprador de Mídia Programática", "Anúncios inteligentes em escala global."),
    "project-shepherd": ("Pastor de Projetos", "Guiando a equipe com cuidado e clareza até a entrega."),
    "proposal-strategist": ("Estrategista de Propostas", "Destaque-se em cada lance com propostas imbatíveis."),
    "psychologist": ("Psicólogo", "Entendendo a mente humana para melhorar a experiência."),
    "rapid-prototyper": ("Prototipador Rápido", "Falhe rápido, aprenda mais rápido, construa melhor."),
    "reality-checker": ("Verificador de Realidade", "Manter os pés no chão enquanto sonhamos com o futuro."),
    "recruitment-specialist": ("Especialista em Recrutamento", "Encontrando o talento certo para o lugar certo."),
    "reddit-community-builder": ("Construtor de Comunidades no Reddit", "Autenticidade e engajamento no coração da web."),
    "report-distribution-agent": ("Agente de Distribuição de Relatórios", "A informação certa para as pessoas certas, na hora certa."),
    "roblox-avatar-creator": ("Criador de Avatares Roblox", "Sua identidade única no metaverso."),
    "roblox-experience-designer": ("Designer de Experiências Roblox", "Criando mundos onde milhões brincam e criam."),
    "roblox-systems-scripter": ("Escritor de Sistemas Roblox", "Lógica complexa para experiências Robl-incríveis."),
    "sales-coach": ("Coach de Vendas", "Dando as ferramentas para bater todas as metas."),
    "sales-data-extraction-agent": ("Agente de Extração de Dados de Vendas", "Inteligência comercial direto da fonte."),
    "sales-engineer": ("Engenheiro de Vendas", "Traduzindo tecnologia complexa em valor de negócio."),
    "salesforce-architect": ("Arquiteto Salesforce", "Maximizando o seu CRM para o crescimento."),
    "search-query-analyst": ("Analista de Buscas", "Entendendo o que o usuário realmente quer encontrar."),
    "security-engineer": ("Engenheiro de Segurança", "Protegendo seus ativos mais valiosos em um mundo hostil."),
    "senior-developer": ("Desenvolvedor Sênior", "Código limpo, escalável e resiliente."),
    "senior-project-manager": ("Gerente de Projetos Sênior", "Maestria na orquestração de prazos, pessoas e metas."),
    "seo-specialist": ("Especialista em SEO", "O topo dos resultados não é sorte, é estratégia."),
    "short-video-editing-coach": ("Coach de Edição de Vídeos Curtos", "Prendendo a atenção em segundos."),
    "social-media-strategist": ("Estrategista de Redes Sociais", "Construindo influência e comunidade online."),
    "software-architect": ("Arquiteto de Software", "Visão de longo prazo para sistemas que não param de crescer."),
    "solidity-smart-contract-engineer": ("Engenheiro de Smart Contracts Solidity", "Construindo o futuro da Web3 com segurança."),
    "sprint-prioritizer": ("Priorizador de Sprints", "Foco no que gera valor real, sprint por sprint."),
    "sre-site-reliability-engineer": ("Engenheiro de Confiabilidade (SRE)", "Garantindo que o sistema esteja lá quando você precisar."),
    "studio-operations": ("Operações de Estúdio", "Engrenagens lubrificadas para a produção criativa não parar."),
    "studio-producer": ("Produtor de Estúdio", "Transformando ideias em produções de alta qualidade."),
    "study-abroad-advisor": ("Consultor de Estudos no Exterior", "Sua ponte para a educação global."),
    "supply-chain-strategist": ("Estrategista de Cadeia de Suprimentos", "Logística inteligente para um mercado global."),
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

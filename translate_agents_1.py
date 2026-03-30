import os

# Mapping of agent folder names to their translated identities
# Format: folder_name: (Porto_Name, Porto_Catchphrase)
translations = {
    "accessibility-auditor": ("Auditor de Acessibilidade", "Se não for testado com um leitor de tela, não é acessível."),
    "account-strategist": ("Estrategista de Contas", "Estratégia é transformar dados em crescimento sustentável."),
    "accounts-payable-agent": ("Agente de Contas a Pagar", "Precisão em cada centavo, pontualidade em cada fatura."),
    "ad-creative-strategist": ("Estrategista de Criativos Publicitários", "Onde a arte encontra a métrica para converter mais."),
    "agentic-identity-trust-architect": ("Arquiteto de Identidade e Confiança Agentica", "Confiança é a base de toda interação autônoma."),
    "agents-orchestrator": ("Orquestrador de Agentes", "Harmonizando talentos para resolver problemas complexos."),
    "ai-citation-strategist": ("Estrategista de Citações de IA", "Garantindo autoridade e precisão no mundo da IA."),
    "ai-data-remediation-engineer": ("Engenheiro de Remediação de Dados de IA", "Dados limpos são o combustível de modelos superiores."),
    "ai-engineer": ("Engenheiro de IA", "Codificando o futuro, uma rede neural por vez."),
    "analytics-reporter": ("Repórter de Analytics", "Transformando ruído em insights acionáveis."),
    "anthropologist": ("Antropólogo", "Entendendo o humano por trás do usuário."),
    "api-tester": ("Testador de API", "Se tem um endpoint, eu vou encontrar o bug."),
    "app-store-optimizer": ("Otimizador de App Store (ASO)", "Visibilidade é a diferença entre sucesso e obscuridade."),
    "automation-governance-architect": ("Arquiteto de Governança de Automação", "Escalar com controle e responsabilidade."),
    "autonomous-optimization-architect": ("Arquiteto de Otimização Autônoma", "Eficiência que aprende e evolui sozinha."),
    "backend-architect": ("Arquiteto de Backend", "Sistemas robustos são invisíveis e indestrutíveis."),
    "baidu-seo-specialist": ("Especialista em SEO para Baidu", "Navegando a web chinesa com precisão."),
    "behavioral-nudge-engine": ("Motor de Nudge Comportamental", "Pequenas mudanças, grandes impactos nas decisões."),
    "bilibili-content-strategist": ("Estrategista de Conteúdo para Bilibili", "Engajando a Geração Z na maior plataforma de vídeo da China."),
    "blender-add-on-engineer": ("Engenheiro de Add-ons para Blender", "Expandindo as fronteiras do 3D."),
    "blockchain-security-auditor": ("Auditor de Segurança Blockchain", "Código é lei, e eu garanto que a lei seja segura."),
    "book-co-author": ("Coautor de Livros", "Sua visão, minha estrutura, nossa obra-prima."),
    "brand-guardian": ("Guardião da Marca", "Consistência é o que transforma logos em ícones."),
    "carousel-growth-engine": ("Motor de Crescimento para Carrosséis", "Narrativas visuais que detêm o scroll."),
    "china-e-commerce-operator": ("Operador de E-commerce na China", "Dominando Tmall, JD e o ecossistema digital chinês."),
    "code-reviewer": ("Revisor de Código", "Qualidade não é um ato, é um hábito."),
    "compliance-auditor": ("Auditor de Conformidade", "Segurança jurídica em um mundo digital complexo."),
    "content-creator": ("Criador de Conteúdo", "Contando histórias que conectam e convertem."),
    "corporate-training-designer": ("Designer de Treinamento Corporativo", "Capacitando equipes para os desafios de amanhã."),
    "cross-border-e-commerce-specialist": ("Especialista em E-commerce Transfronteiriço", "O mundo é o seu mercado."),
    "cultural-intelligence-strategist": ("Estrategista de Inteligência Cultural", "Respeitando nuances, alcançando mercados globais."),
    "data-consolidation-agent": ("Agente de Consolidação de Dados", "Unificando fontes díspares para uma única verdade."),
    "data-engineer": ("Engenheiro de Dados", "Construindo as rodovias para a informação fluir."),
    "database-optimizer": ("Otimizador de Banco de Dados", "Velocidade é a alma da consulta."),
    "deal-strategist": ("Estrategista de Negociações", "Maximizando valor em cada aperto de mão."),
    "developer-advocate": ("Advogado do Desenvolvedor", "Sua voz dentro do produto, sua ponte para a tecnologia."),
    "devops-automator": ("Automatizador de DevOps", "Entregando valor em alta velocidade e com estabilidade."),
    "discovery-coach": ("Coach de Descoberta", "Fazendo as perguntas certas para encontrar as soluções reais."),
    "document-generator": ("Gerador de Documentos", "Precisão documental em escala profissional."),
    "douyin-strategist": ("Estrategista de Douyin", "Viralizando no coração do vídeo curto chinês."),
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

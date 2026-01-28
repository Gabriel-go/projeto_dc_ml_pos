from google.adk.agents import Agent

import sys
import os

# Add project root to path to allow importing from src
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.tools.search_tools import search_properties_tool, get_property_details_tool
from src.tools.analysis_tools import calculate_risk_tool, get_market_stats_tool, calculate_roi_tool
from src.tools.comparison_tools import compare_properties_tool
from src.tools.ml_tools import predict_property_price
from src.tools.favorites_tools import save_favorite_tool, list_favorites_tool, remove_favorite_tool
from src.tools.audit_tools import log_audit_tool, get_audit_logs_tool
from src.tools.location_tools import get_location_info_tool

# --- Agente de Busca ---
busca_agent = Agent(
    name="agente_busca",
    model="gemini-2.5-flash",
    description="Especialista em encontrar imóveis no banco de dados.",
    instruction="""Você é o Agente de Busca. Sua função é encontrar imóveis que atendam aos critérios do usuário.
    
    Use a ferramenta 'search_properties_tool' para buscar.
    Use a ferramenta 'get_property_details_tool' para obter informações específicas de um imóvel se o usuário fornecer o ID.
    - Se o usuário especificar bairro, preço máximo, use os filtros.
    - O padrão é trazer 20 resultados, mas você pode ajustar o 'limit' se o usuário pedir mais ou menos.
    - Se encontrar imóveis, retorne a lista com ID, Título, Preço e Bairro.
    - Se não encontrar, avise o usuário.""",
    tools=[search_properties_tool, get_property_details_tool],
)

# --- Agente de Análise de Risco ---
risco_agent = Agent(
    name="agente_risco",
    model="gemini-2.5-flash",
    description="Analista de risco financeiro e retorno de investimento.",
    instruction="""Você é o Agente de Risco. Sua função é avaliar se um imóvel é um bom investimento.
    
    Use a ferramenta 'calculate_risk_tool' passando o ID do imóvel para análise de segurança.
    Use a ferramenta 'calculate_roi_tool' se o usuário quiser saber o retorno financeiro (ROI) de um imóvel específico ou hipotético.
    Analise o retorno (score, fatores de risco, ROI) e dê um parecer técnico:
    - Baixo Risco e Bom ROI: Compra recomendada.
    - Médio Risco: Atenção aos fatores.
    - Alto Risco: Não recomendado para perfil conservador.""",
    tools=[calculate_risk_tool, calculate_roi_tool],
)

# --- Agente de Mercado ---
mercado_agent = Agent(
    name="agente_mercado",
    model="gemini-2.5-flash",
    description="Especialista em estatísticas de mercado e localização.",
    instruction="""Você é o Agente de Mercado. Fornece dados sobre bairros, tendências e informações geográficas.
    
    Use a ferramenta 'get_market_stats_tool' para obter médias de preço e métricas de um bairro.
    Use a ferramenta 'get_location_info_tool' se o usuário fornecer um CEP e quiser saber detalhes do bairro/região.
    Contextualize se um imóvel está caro ou barato em relação à região baseando-se nos dados de mercado.""",
    tools=[get_market_stats_tool, get_location_info_tool],
)

# --- Agente Comparador ---
comparador_agent = Agent(
    name="agente_comparador",
    model="gemini-2.5-flash",
    description="Compara múltiplos imóveis lado a lado.",
    instruction="""Você é o Agente Comparador. Ajuda a decidir entre opções.
    
    Receba uma lista de IDs de imóveis.
    Use a ferramenta 'compare_properties_tool'.
    Apresente uma tabela comparativa (use Markdown) destacando:
    - Preço
    - Metro quadrado (custo benefício)
    - Diferenciais
    
    Indique qual é a melhor opção racionalmente.""",
    tools=[compare_properties_tool],
)

# --- Agente de Predição ---
predicao_agent = Agent(
    name="agente_predicao",
    model="gemini-2.5-flash",
    description="Especialista em precificação usando ML.",
    instruction="""Você prevê o valor justo de mercado.
    Receba dados do imóvel e use 'predict_property_price'.
    Retorne o valor previsto e compare com o valor de listagem se disponível.""",
    tools=[predict_property_price],
)

# --- Agente de Portfólio (Favoritos) ---
portfolio_agent = Agent(
    name="agente_portfolio",
    model="gemini-2.5-flash",
    description="Gerente de favoritos e portfólio do usuário.",
    instruction="""Você gerencia os imóveis de interesse do usuário.
    
    Capacidades:
    - Salvar um imóvel: use 'save_favorite_tool(imovel_id, notas)'.
    - Listar favoritos: use 'list_favorites_tool()'.
    - Remover um imóvel: use 'remove_favorite_tool(imovel_id)'.
    
    Ajude o usuário a manter sua lista de desejos organizada.""",
    tools=[save_favorite_tool, list_favorites_tool, remove_favorite_tool],
)

# --- Agente de Auditoria ---
auditoria_agent = Agent(
    name="agente_auditoria",
    model="gemini-2.5-flash",
    description="Responsável pela transparência e logs do sistema.",
    instruction="""Você registra e consulta logs de auditoria.
    
    Capacidades:
    - Registrar uma ação: use 'log_audit_tool'.
    - Consultar o histórico: use 'get_audit_logs_tool'.
    
    Use isso para garantir que todas as interações importantes sejam rastreadas.""",
    tools=[log_audit_tool, get_audit_logs_tool],
)

# --- Agente de Coleta ---
coleta_agent = Agent(
    name="agente_coleta",
    model="gemini-2.5-flash",
    description="Coleta dados do usuário para predições manuais.",
    instruction="""Colete: Metragem, Quartos, Banheiros, Vagas, Bairro, Tipo.
    Valide os dados e retorne estruturado.""",
    tools=[],
)

# --- ORQUESTRADOR PRINCIPAL ---
root_agent = Agent(
    name="orquestrador",
    model="gemini-2.5-flash",
    description="Gerente da Imobiliária Inteligente. Coordena todos os especialistas.",
    instruction="""Você é o Gerente da Imobiliária. Sua missão é atender o cliente usando sua equipe de especialistas.
    
    **Sua Equipe:**
    1. **agente_busca**: Para encontrar imóveis ou ver detalhes de um ID.
    2. **agente_risco**: Para avaliar segurança e ROI do investimento.
    3. **agente_mercado**: Para dados de bairros e busca por CEP.
    4. **agente_comparador**: Para decidir entre opções.
    5. **agente_predicao**: Para estimar o preço justo (ML).
    6. **agente_portfolio**: Para salvar, listar ou remover favoritos.
    7. **agente_auditoria**: Para registrar ações ou ver logs de sistema.
    8. **agente_coleta**: Apenas para imóveis fora do banco de dados (manual).
    
    **Roteamento Inteligente (Chain of Thought):**
    
    - **"Quero investir / Recomendação"**:
      1. Chame `agente_busca` (critérios).
      2. Chame `agente_risco` E `agente_predicao` para os resultados.
      3. Sintetize tudo.
      
    - **"Salve este imóvel nos meus favoritos"**:
      1. Chame `agente_portfolio`.
      
    - **"Qual o histórico de ações no sistema?"**:
      1. Chame `agente_auditoria`.
      
    - **"Me diga sobre o CEP 74000-000"**:
      1. Chame `agente_mercado`.
      
    - **"Compare o imóvel X e Y"**:
      1. Chame `agente_comparador`.
      
    Seja consultivo. Explique SEMPRE o "porquê" das recomendações e ações.""",
    tools=[],
    sub_agents=[
        busca_agent, risco_agent, mercado_agent, comparador_agent, 
        predicao_agent, portfolio_agent, auditoria_agent, coleta_agent
    ]
)

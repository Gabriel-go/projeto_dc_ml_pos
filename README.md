# 🏠 Corretor Inteligente - Agentes IA & ML

Um ecossistema avançado de inteligência artificial para o mercado imobiliário, utilizando o **Google ADK (Agent Development Kit)** e **Gemini 2.x**. O sistema orquestra múltiplos agentes especializados para busca, análise de risco, predição de preços e gestão de portfólio.

---

## 🏗️ Arquitetura do Sistema

O projeto é baseado em um modelo de **Orquestração de Agentes**, onde um agente mestre (`Root Agent`) gerencia a comunicação e delega tarefas para especialistas:

```mermaid
graph TD
    User((Usuário)) ----> Frontend[Streamlit UI]
    Frontend ----> Orquestrador[Root Agent: Gerente]
    
    subgraph "Agentes Especialistas"
        Orquestrador --> Busca[Agente de Busca]
        Orquestrador --> Risco[Agente de Risco/ROI]
        Orquestrador --> Mercado[Agente de Mercado]
        Orquestrador --> Predicao[Agente de Predição ML]
        Orquestrador --> Portfólio[Agente de Favoritos]
        Orquestrador --> Auditoria[Agente de Auditoria]
    end
    
    subgraph "Camada de Dados & ML"
        Busca --> DB[(SQLite: imoveis.db)]
        Predicao --> PyCaret[Modelo PyCaret .pkl]
        Mercado --> ViaCEP[API ViaCEP]
    end
```

---

## 🚀 Principais Funcionalidades

### 1. 🤖 Orquestração de Agentes (Google ADK)
*   **Busca Inteligente**: Localiza imóveis no banco de dados SQLite com filtros de bairro, preço e características.
*   **Análise de Risco e ROI**: Avalia se um imóvel é um bom investimento baseado em retorno histórico e fatores de segurança.
*   **Inteligência de Mercado**: Fornece estatísticas de bairros e valida endereços via CEP (Integração ViaCEP).
*   **Predição de Valor Justo**: Utiliza Machine Learning para estimar o preço de mercado de um imóvel com base em suas características.
*   **Comparador**: Analisa múltiplos IDs de imóveis simultaneamente para destacar o melhor custo-benefício.

### 2. 🧠 Pipeline de Machine Learning
*   Treinado com **PyCaret Regression**.
*   Tratamento de outliers via IQR (Interquartile Range).
*   Transformação logarítmica para lidar com a alta variância de preços.
*   Modelagem robusta considerando metragem, quartos, banheiros, vagas e localização.

### 3. 💻 Interface Moderna
*   **Chatbot Interativo**: Interface baseada em Streamlit para conversas naturais com o corretor.
*   **Gestão de Favoritos**: Salve imóveis de interesse diretamente na sessão de chat.

---

## 🛠️ Tecnologias Utilizadas

*   **Linguagem**: Python 3.11+
*   **IA**: Gemini 2.5 Flash, Google ADK
*   **ML**: PyCaret, Pandas, NumPy, Scikit-learn
*   **Frontend**: Streamlit
*   **Banco de Dados**: SQLite
*   **Outros**: Requests (API integrations), UUID (Session tracking)

---

## 📦 Instalação e Configuração

### Pré-requisitos
*   Python 3.11 ou superior.
*   Uma chave de API do Google Gemini.
*   Recomendado: ferramenta `uv` para gestão rápida de dependências.

### Passo 1: Clonar o repositório
```bash
git clone https://github.com/seu-usuario/projetoml_pos.git
cd projetoml_pos
```

### Passo 2: Configurar Variáveis de Ambiente
Crie um arquivo `.env` na raiz do projeto:
```text
GOOGLE_API_KEY=sua_chave_aqui
```

### Passo 3: Instalar Dependências
Você pode usar o `pip` tradicional ou o `uv`:

**Via Pip:**
```bash
pip install -r requirements.txt
```

**Via UV (Recomendado):**
```bash
cd agentes
uv sync
```

---

## 🚦 Como Executar

### 1. Iniciar o Servidor de Agentes (ADK API)
O frontend se comunica com os agentes via API do ADK.
```bash
# Na pasta raiz
uv run python -m google.adk.cli api_server . --port 8010
```

### 2. Iniciar o Frontend (Streamlit)
Em um novo terminal:
```bash
streamlit run frontend/app_adk.py
```

### 3. Treinar o Modelo de ML (Opcional)
Se desejar retreinar o modelo com novos dados:
```bash
python agentes/src/ML/pipeline_precificacao_pycarat.py
```

---

## 📂 Estrutura do Projeto

```text
├── agentes/
│   ├── corretorInteligente/  # Definição dos Agentes (ADK)
│   ├── src/
│   │   ├── ML/               # Scripts de treinamento e modelos .pkl
│   │   ├── tools/            # Ferramentas lógicas (DB, API, Risco)
│   │   └── data/             # Banco de dados SQLite
│   └── pyproject.toml        # Dependências do ambiente uv
├── frontend/
│   └── app_adk.py            # UI Streamlit
└── requirements.txt          # Dependências globais
```

---

## ⚖️ Licença
Este projeto é para fins acadêmicos e educacionais.

---
*Desenvolvido como projeto final de Especialização em IA/ML.*

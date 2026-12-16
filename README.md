# 📊 Agente Especialista em Análise de Vendas

Aplicação web desenvolvida em **Python** e **Streamlit** que atua como um agente analista de dados corporativos para a gestão interna. A partir do upload de um arquivo **CSV** de vendas, o sistema realiza levantamentos estatísticos, identifica o melhor e o pior vendedor, gera visualizações gráficas pertinentes, responde a análises específicas e armazena o histórico completo em banco de dados **SQLite3**.

---

## 🎯 Funcionalidades

- **Acesso Restrito (Login)**: Tela inicial de autenticação para uso interno da gestão.
- **Análise Geral Automatizada**: Processa o CSV enviado e apresenta o levantamento completo de indicadores (faturamento total, ticket médio, ranking de vendedores e diagnóstico de produtos) com sugestões práticas de ação.
- **Janela de Análise Específica + Gráficos**: Permite solicitar consultas direcionadas sobre os dados carregados, exibindo gráficos comparativos via `matplotlib` quando pertinente.
- **Memória Persistente (`SQLite3`)**: Exibe primeiro o resultado completo na interface e, em seguida, salva o registro integral no banco local (`memoria_agente.db`) para consulta na barra lateral.
- **Inferência de Alta Velocidade (`Groq`)**: Utiliza o modelo `openai/gpt-oss-120b` na API da Groq, com pré-processamento matemático feito em `pandas` na CPU para manter baixo consumo de memória RAM.

---

## 🛠️ Stack Tecnológica

- **Linguagem:** Python 3.10+
- **Interface Web:** Streamlit
- **Processamento e Gráficos:** Pandas & Matplotlib
- **LLM / Inferência:** Groq API (`openai/gpt-oss-120b`)
- **Banco de Dados:** SQLite3 (nativo do Python)

---

## 📁 Estrutura do Projeto

```text
├── app.py                 # Aplicação principal (Login, UI Streamlit, Agente Groq e SQLite3)
├── gerar_dados.py         # Script auxiliar para gerar dataset fictício de vendas (90 linhas)
├── vendas_ficticias.csv   # Arquivo CSV de exemplo com 3 vendedores e 30 vendas cada
├── requirements.txt       # Dependências do projeto para instalação local e deploy
├── .gitignore             # Ignora cache Python, arquivos .db e variáveis locais
└── README.md              # Documentação do projeto

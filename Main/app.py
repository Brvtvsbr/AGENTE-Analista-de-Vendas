import os
from groq import Groq
from dotenv import load_dotenv
# ==============================================================================
# LEITURA SEGURA DA CHAVE GROQ (PRIORIDADE PARA VARIÁVEL DE AMBIENTE NO RENDER)
# 1. Lê GROQ_API_KEY do ambiente (ideal para Render e testes isolados no terminal).
# 2. Se não existir no ambiente, usa a variável local 'key' do código.
# 3. Remove espaços em branco e ignora placeholders comuns.
# ==============================================================================
key = ""  # Preencha apenas em teste local caso não use variável de ambiente

load_dotenv()

PLACEHOLDERS = {" ", "SUA_GROQ_API_KEY_AQUI", "GROQ_API_KEY", "COLE_SUA_CHAVE_AQUI"}


def obter_groq_api_key() -> str:
    chave_env = (os.getenv("GROQ_API_KEY") or "").strip()
    if chave_env and chave_env not in PLACEHOLDERS:
        return chave_env

    chave_local = (key or "").strip()
    if chave_local and chave_local not in PLACEHOLDERS:
        return chave_local

    return ""


GROQ_API_KEY = obter_groq_api_key()


def criar_cliente_groq() -> Groq:
    if not GROQ_API_KEY:
        raise ValueError(
            "Chave da API Groq não configurada. Defina a variável de ambiente GROQ_API_KEY "
            "ou preencha a variável 'key' no app.py."
        )
    return Groq(api_key=GROQ_API_KEY)
import os
import sqlite3
from datetime import datetime
import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st
from groq import Groq

# ==============================================================================
# BLOCO 1: VARIÁVEL DA API KEY E CONFIGURAÇÃO DA PÁGINA
# A variável 'key' centraliza a chave da API Groq (sem campo na interface).
# Caso exista a variável de ambiente GROQ_API_KEY no servidor/Render, ela é
# usada como alternativa caso 'key' esteja vazia.
# ==============================================================================
key = "SUA_GROQ_API_KEY_AQUI"
GROQ_API_KEY = key.strip() if key and key != "SUA_GROQ_API_KEY_AQUI" else os.getenv("GROQ_API_KEY", "")

st.set_page_config(page_title="Agente Analista de Vendas", page_icon="📊", layout="wide")

if "autenticado" not in st.session_state:
    st.session_state["autenticado"] = False


# ==============================================================================
# BLOCO 2: BANCO DE DADOS SQLITE3 (MEMÓRIA PERSISTENTE)
# Armazena análises completas (gerais e específicas) na tabela 'historico_analises'.
# ==============================================================================
def inicializar_banco():
    conn = sqlite3.connect("memoria_agente.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS historico_analises (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            data_hora TEXT,
            nome_arquivo TEXT,
            tipo_analise TEXT,
            pergunta_especifica TEXT,
            relatorio_completo TEXT
        )
    """)
    conn.commit()
    conn.close()


def salvar_analise_completa(nome_arquivo, tipo_analise, pergunta_especifica, relatorio_completo):
    conn = sqlite3.connect("memoria_agente.db")
    cursor = conn.cursor()
    data_atual = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
    cursor.execute(
        """
        INSERT INTO historico_analises
            (data_hora, nome_arquivo, tipo_analise, pergunta_especifica, relatorio_completo)
        VALUES (?, ?, ?, ?, ?)
        """,
        (data_atual, nome_arquivo, tipo_analise, pergunta_especifica, relatorio_completo),
    )
    conn.commit()
    conn.close()


def buscar_memoria():
    conn = sqlite3.connect("memoria_agente.db")
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT id, data_hora, nome_arquivo, tipo_analise, pergunta_especifica, relatorio_completo
        FROM historico_analises
        ORDER BY id DESC
        LIMIT 15
        """
    )
    registros = cursor.fetchall()
    conn.close()
    return registros


inicializar_banco()


# ==============================================================================
# BLOCO 3: TELA DE LOGIN
# Valida as credenciais de teste (Usuário: Adm | Senha: 1234).
# ==============================================================================
if not st.session_state["autenticado"]:
    st.title("🔒 Acesso Restrito - Gestão Interna")
    st.markdown("Insira suas credenciais para acessar o Agente Analista de Vendas.")

    with st.form("form_login"):
        usuario = st.text_input("Usuário")
        senha = st.text_input("Senha", type="password")
        botao_entrar = st.form_submit_button("Entrar")

        if botao_entrar:
            if usuario == "Adm" and senha == "1234":
                st.session_state["autenticado"] = True
                st.rerun()
            else:
                st.error("Usuário ou senha incorretos. Tente novamente.")
    st.stop()


# ==============================================================================
# BLOCO 4: BARRA LATERAL (CONTROLE DE SESSÃO E MEMÓRIA SQLITE)
# Exibe o botão de sair e o histórico completo salvo no SQLite3.
# ==============================================================================
with st.sidebar:
    st.header("🧭 Navegação e Memória")
    if st.button("Sair (Logout)"):
        st.session_state["autenticado"] = False
        st.rerun()

    st.divider()
    st.subheader("🗄️ Memória de Análises (SQLite)")
    historico = buscar_memoria()
    if historico:
        for reg_id, data_hora, arq, tipo, pergunta, relatorio in historico:
            titulo_item = f"#{reg_id} | {tipo} | {arq} ({data_hora})"
            with st.expander(titulo_item):
                if pergunta:
                    st.caption(f"Solicitação: {pergunta}")
                st.markdown(relatorio)
    else:
        st.caption("Nenhuma análise armazenada até o momento.")


# ==============================================================================
# BLOCO 5: FUNÇÕES AUXILIARES DE ANÁLISE E GRÁFICOS
# Calcula métricas objetivas com Pandas e gera gráficos pertinentes quando há
# colunas numéricas e categóricas compatíveis ou solicitação específica.
# ==============================================================================
def montar_resumo_dados(df: pd.DataFrame) -> str:
    partes = [f"Linhas: {len(df)} | Colunas: {list(df.columns)}"]
    partes.append("\n--- ESTATÍSTICAS GERAIS ---\n" + df.describe(include="all").to_string())

    if "Vendedor" in df.columns and "Valor_Total" in df.columns:
        por_vendedor = (
            df.groupby("Vendedor", as_index=False)
            .agg(
                Faturamento_Total=("Valor_Total", "sum"),
                Quantidade_Itens=("Quantidade", "sum") if "Quantidade" in df.columns else ("Valor_Total", "count"),
                Num_Vendas=("Valor_Total", "count"),
                Ticket_Medio=("Valor_Total", "mean"),
            )
            .sort_values("Faturamento_Total", ascending=False)
        )
        partes.append("\n--- DESEMPENHO POR VENDEDOR ---\n" + por_vendedor.to_string(index=False))

    if "Produto" in df.columns and "Valor_Total" in df.columns:
        por_produto = (
            df.groupby("Produto", as_index=False)
            .agg(
                Receita_Total=("Valor_Total", "sum"),
                Quantidade_Vendida=("Quantidade", "sum") if "Quantidade" in df.columns else ("Valor_Total", "count"),
            )
            .sort_values("Receita_Total", ascending=False)
        )
        partes.append("\n--- DESEMPENHO POR PRODUTO ---\n" + por_produto.to_string(index=False))

    return "\n".join(partes)


def chamar_agente_groq(system_prompt: str, user_prompt: str) -> str:
    if not GROQ_API_KEY:
        raise ValueError(
            "A variável 'key' está vazia e não há GROQ_API_KEY configurada no ambiente. "
            "Preencha a variável 'key' no início do arquivo app.py."
        )
    cliente = Groq(api_key=GROQ_API_KEY)
    resposta = cliente.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.2,
        max_tokens=2048,
    )
    return resposta.choices[0].message.content


def exibir_grafico_pertinente(df: pd.DataFrame, pergunta_especifica: str = ""):
    """
    Gera gráfico de barras quando há dados de vendas por vendedor/produto
    e o contexto envolve desempenho, comparação ou visualização gráfica.
    """
    texto_alvo = pergunta_especifica.lower()
    pede_grafico = any(
        palavra in texto_alvo
        for palavra in ["gráfico", "grafico", "visual", "plot", "compar", "vendedor", "produto", "melhor", "pior"]
    )

    if not pergunta_especifica or pede_grafico:
        if "Vendedor" in df.columns and "Valor_Total" in df.columns:
            agrupado = df.groupby("Vendedor")["Valor_Total"].sum().sort_values(ascending=True)
            fig, ax = plt.subplots(figsize=(7, 3.5))
            agrupado.plot(kind="barh", ax=ax, color="#2563EB")
            ax.set_title("Faturamento Total por Vendedor")
            ax.set_xlabel("Valor Total (R$)")
            ax.set_ylabel("Vendedor")
            plt.tight_layout()
            st.pyplot(fig)
            plt.close(fig)


# ==============================================================================
# BLOCO 6: INTERFACE PRINCIPAL, ANÁLISE GERAL E ANÁLISE ESPECÍFICA
# 1) Exibe primeiro a análise completa na tela.
# 2) Só após exibir a análise completa, salva no SQLite3.
# 3) Oferece janela dedicada a consultas específicas + visualização gráfica.
# ==============================================================================
SYSTEM_PROMPT_BASE = """
Você é um agente especializado exclusivamente em análise de dados de vendas corporativas,
atendendo à gestão interna da empresa com comunicação direta, objetiva e polida.

REGRAS ESTRITAS:
1. Apenas analise os dados de vendas fornecidos, identifique o melhor e o pior vendedor,
   aponte padrões relevantes, faça o levantamento dos indicadores e sugira ações práticas.
2. Não execute nenhuma tarefa fora da análise de dados de vendas e sugestões de ação relacionadas.
3. Baseie-se estritamente nos dados fornecidos no CSV, sem inventar informações.
"""

st.title("📊 Agente Analista de Vendas")
st.markdown("Carregue o arquivo **CSV** de vendas para realizar a análise geral ou solicitar uma análise específica.")

arquivo_csv = st.file_uploader("Carregar arquivo CSV de vendas", type=["csv"])

if arquivo_csv is not None:
    try:
        df = pd.read_csv(arquivo_csv)

        st.subheader("Pré-visualização dos Dados")
        st.dataframe(df.head(10), use_container_width=True)

        resumo_dados = montar_resumo_dados(df)
        csv_completo = df.to_csv(index=False)

        col1, col2 = st.columns(2)

        # ----------------------------------------------------------------------
        # AÇÃO A: ANÁLISE COMPLETA (EXIBIDA ANTES DE ARMAZENAR NO SQLITE3)
        # ----------------------------------------------------------------------
        with col1:
            st.markdown("### 📋 Análise Geral de Vendas")
            if st.button("🚀 Realizar Análise", type="primary"):
                with st.spinner("Gerando análise completa..."):
                    prompt_geral = f"""
                    Analise o arquivo '{arquivo_csv.name}' com foco na gestão interna.
                    Apresente de forma completa e estruturada:
                    1. Resumo dos indicadores gerais (faturamento total, volume e ticket médio).
                    2. Identificação clara do melhor vendedor e do pior vendedor (e demais posições).
                    3. Levantamento dos fatores que explicam os resultados.
                    4. Sugestões práticas de ações para a equipe de vendas.

                    {resumo_dados}

                    --- DADOS CSV ---
                    {csv_completo}
                    """
                    relatorio_completo = chamar_agente_groq(SYSTEM_PROMPT_BASE, prompt_geral)

                # Passo 1: Apresenta a análise completa na tela primeiro
                st.markdown("### Resultado Completo da Análise")
                st.markdown(relatorio_completo)
                exibir_grafico_pertinente(df)

                # Passo 2: Somente após apresentar na tela, armazena no banco SQLite3
                salvar_analise_completa(
                    nome_arquivo=arquivo_csv.name,
                    tipo_analise="Análise Geral",
                    pergunta_especifica="",
                    relatorio_completo=relatorio_completo,
                )
                st.success("Análise completa exibida e salva na memória SQLite3.")

        # ----------------------------------------------------------------------
        # AÇÃO B: JANELA DE ANÁLISE ESPECÍFICA + GRÁFICO PERTINENTE
        # ----------------------------------------------------------------------
        with col2:
            st.markdown("### 🎯 Janela de Análise Específica")
            with st.form("form_analise_especifica"):
                pergunta_usuario = st.text_area(
                    "Solicite uma análise específica sobre os dados de vendas",
                    placeholder="Ex.: Compare o desempenho entre o melhor e o pior vendedor e indique ações para elevar o ticket médio.",
                    height=110,
                )
                enviar_especifica = st.form_submit_button("Executar Análise Específica")

            if enviar_especifica:
                if not pergunta_usuario.strip():
                    st.warning("Digite uma solicitação de análise específica antes de enviar.")
                else:
                    with st.spinner("Processando análise específica..."):
                        prompt_especifico = f"""
                        Com base exclusivamente nos dados do arquivo '{arquivo_csv.name}',
                        responda de forma direta, objetiva e polida à seguinte solicitação da gestão:
                        "{pergunta_usuario.strip()}"

                        Inclua o levantamento numérico pertinente e sugestões práticas de ação,
                        respeitando estritamente o escopo de análise de vendas.

                        {resumo_dados}

                        --- DADOS CSV ---
                        {csv_completo}
                        """
                        resposta_especifica = chamar_agente_groq(SYSTEM_PROMPT_BASE, prompt_especifico)

                    # Passo 1: Apresenta a resposta completa e o gráfico pertinente antes de salvar
                    st.markdown("### Resposta da Análise Específica")
                    st.markdown(resposta_especifica)
                    exibir_grafico_pertinente(df, pergunta_especifica=pergunta_usuario)

                    # Passo 2: Armazena o resultado completo na memória SQLite3
                    salvar_analise_completa(
                        nome_arquivo=arquivo_csv.name,
                        tipo_analise="Análise Específica",
                        pergunta_especifica=pergunta_usuario.strip(),
                        relatorio_completo=resposta_especifica,
                    )
                    st.success("Análise específica exibida e registrada no SQLite3.")

    except Exception as erro:
        st.error(f"Falha ao processar a análise: {erro}")
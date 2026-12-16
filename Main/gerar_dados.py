import pandas as pd
import random
from datetime import datetime, timedelta

# ==============================================================================
# BLOCO 1: CONFIGURAÇÃO DOS DADOS FICTÍCIOS
# Definimos os 3 vendedores, produtos e valores base para simular a operação.
# ==============================================================================
vendedores = ["Carlos Silva", "Mariana Costa", "Roberto Alves"]
produtos = [
    ("Software ERP Básico", 1500.00),
    ("Consultoria de Implantação", 2800.00),
    ("Licença Adicional", 450.00),
    ("Suporte Premium Anual", 1200.00)
]

dados = []
data_inicial = datetime(2026, 10, 1)

# ==============================================================================
# BLOCO 2: GERAÇÃO DAS 30 LINHAS POR VENDEDOR (TOTAL = 90 LINHAS)
# O loop externo percorre cada vendedor e o interno gera 30 vendas individuais.
# ==============================================================================
for vendedor in vendedores:
    for i in range(30):
        # Escolhe um produto aleatório da lista
        produto, preco_unit = random.choice(produtos)
        
        # Define quantidades diferentes para criar variação natural de desempenho
        if vendedor == "Mariana Costa":
            quantidade = random.randint(2, 6)  # Vendedora de alta performance
        elif vendedor == "Carlos Silva":
            quantidade = random.randint(1, 4)  # Desempenho intermediário
        else:
            quantidade = random.randint(1, 2)  # Vendedor com menor volume
            
        valor_total = preco_unit * quantidade
        data_venda = (data_inicial + timedelta(days=random.randint(0, 60))).strftime("%Y-%m-%d")
        
        dados.append({
            "Data": data_venda,
            "Vendedor": vendedor,
            "Produto": produto,
            "Quantidade": quantidade,
            "Valor_Unitario": preco_unit,
            "Valor_Total": valor_total
        })

# ==============================================================================
# BLOCO 3: EXPORTAÇÃO PARA CSV
# Converte a lista em um DataFrame do Pandas e salva em disco sem o índice numérico.
# ==============================================================================
df_vendas = pd.DataFrame(dados)
df_vendas.to_csv("vendas_ficticias.csv", index=False, encoding="utf-8")

print("Arquivo 'vendas_ficticias.csv' gerado com sucesso!")
print(f"Total de registros: {len(df_vendas)} linhas.")
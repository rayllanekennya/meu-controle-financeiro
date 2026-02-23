import streamlit as st
import pandas as pd
from datetime import datetime
import os

# Configuração da página para parecer um App de celular
st.set_page_config(page_title="Meu Controle Financeiro", page_icon="💰")

# Nome do arquivo onde os dados serão salvos
DB_FILE = "meus_gastos.csv"

# Criar o arquivo se não existir
if not os.path.exists(DB_FILE):
    df = pd.DataFrame(columns=["Data", "Valor", "Detalhes", "Categoria", "Periodo"])
    df.to_csv(DB_FILE, index=False)

# Título do App
st.title("💸 Controle de Gastos")

# --- FORMULÁRIO DE ENTRADA ---
with st.container():
    st.subheader("Novo Lançamento")
    
    valor = st.number_input("Valor (R$)", min_value=0.0, format="%.2f")
    detalhes = st.text_input("Detalhes (ex: Água, Internet)")
    
    col1, col2 = st.columns(2)
    with col1:
        categoria = st.selectbox("Categoria", ["ESSENCIAL", "PESSOAL", "RESERVA", "OUTROS", "CARTÃO LÁYLA"])
    with col2:
        periodo = st.selectbox("Período", ["Dia 01", "Dia 15"])

    if st.button("SALVAR NO APP", use_container_width=True):
        # Criar nova linha
        nova_linha = {
            "Data": datetime.now().strftime("%d/%m/%Y %H:%M"),
            "Valor": valor,
            "Detalhes": detalhes,
            "Categoria": categoria,
            "Periodo": periodo
        }
        
        # Salvar no CSV
        df_atual = pd.read_csv(DB_FILE)
        df_novo = pd.concat([df_atual, pd.DataFrame([nova_linha])], ignore_index=True)
        df_novo.to_csv(DB_FILE, index=False)
        
        st.success("Gasto registrado com sucesso!")
        st.balloons()

# --- RESUMO VISUAL ---
st.divider()
df_visualizar = pd.read_csv(DB_FILE)

if not df_visualizar.empty:
    st.subheader("Resumo por Categoria")
    # Agrupar valores para o gráfico
    resumo = df_visualizar.groupby("Categoria")["Valor"].sum()
    st.bar_chart(resumo)
    
    st.subheader("Últimos Lançamentos")
    st.dataframe(df_visualizar.tail(5), use_container_width=True)
else:
    st.info("Nenhum gasto registrado ainda.")
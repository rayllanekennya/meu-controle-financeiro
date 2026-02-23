import streamlit as st
import pandas as pd
from datetime import datetime
import os

st.set_page_config(page_title="Meu App Financeiro", page_icon="💰")

DB_FILE = "meus_gastos.csv"

# Inicializar arquivo com as novas colunas
if not os.path.exists(DB_FILE):
    df = pd.DataFrame(columns=["Data", "Valor", "Detalhes", "Categoria", "Quinzena", "Tipo", "Status"])
    df.to_csv(DB_FILE, index=False)

def carregar_dados():
    return pd.read_csv(DB_FILE)

df = carregar_dados()

# --- LÓGICA DE SALDO ---
# Entradas totais
total_entradas = df[df["Tipo"] == "Entrada"]["Valor"].sum()
# Saídas que já foram marcadas como PAGAS
total_saidas_pagas = df[(df["Tipo"] == "Saída") & (df["Status"] == "Pago")]["Valor"].sum()
# Contas que ainda vão vencer (Lançamentos Futuros)
total_pendente = df[(df["Tipo"] == "Saída") & (df["Status"] == "Pendente")]["Valor"].sum()

saldo_atual = total_entradas - total_saidas_pagas

# --- INTERFACE: TOPO DO APP ---
st.title("💸 Financeiro Pessoal")

c1, c2 = st.columns(2)
with c1:
    st.metric("Saldo Atual", f"R$ {saldo_atual:,.2f}")
with c2:
    st.metric("A Pagar (Futuro)", f"R$ {total_pendente:,.2f}", delta_color="inverse")

st.divider()

# --- FORMULÁRIO DE LANÇAMENTO ---
with st.expander("➕ Novo Lançamento / Lembrete"):
    tipo = st.radio("O que deseja registrar?", ["Saída", "Entrada"], horizontal=True)
    
    valor = st.number_input("Valor (R$)", min_value=0.0, format="%.2f")
    detalhes = st.text_input("Descrição (ex: Salário, Aluguel, Luz)")
    
    col_a, col_b = st.columns(2)
    with col_a:
        categoria = st.selectbox("Categoria", ["ESSENCIAL", "PESSOAL", "RESERVA", "OUTROS", "CARTÃO LÁYLA", "RENDA"])
    with col_b:
        quinzena = st.selectbox("Período", ["1ª Quinzena", "2ª Quinzena"])
    
    # Se for saída, perguntar se já pagou ou se é lembrete futuro
    status = "Pago"
    if tipo == "Saída":
        ja_pago = st.checkbox("Já está pago?")
        status = "Pago" if ja_pago else "Pendente"

    if st.button("SALVAR NO APP", use_container_width=True):
        nova_linha = {
            "Data": datetime.now().strftime("%d/%m/%Y"),
            "Valor": valor,
            "Detalhes": detalhes,
            "Categoria": categoria,
            "Quinzena": quinzena,
            "Tipo": tipo,
            "Status": status
        }
        df_novo = pd.concat([df, pd.DataFrame([nova_linha])], ignore_index=True)
        df_novo.to_csv(DB_FILE, index=False)
        st.success("Registrado!")
        st.rerun()

# --- VISUALIZAÇÃO ---
tab1, tab2 = st.tabs(["🗓️ Lembretes/Futuro", "📋 Histórico Geral"])

with tab1:
    st.subheader("Contas Pendentes")
    pendentes = df[df["Status"] == "Pendente"]
    if not pendentes.empty:
        st.dataframe(pendentes[["Quinzena", "Detalhes", "Valor", "Categoria"]], use_container_width=True)
    else:
        st.info("Nenhuma conta pendente para o futuro!")

with tab2:
    st.subheader("Todos os Lançamentos")
    st.dataframe(df.sort_index(ascending=False), use_container_width=True)

# Botão para limpar tudo (CUIDADO)
if st.sidebar.button("Limpar Dados"):
    if os.path.exists(DB_FILE):
        os.remove(DB_FILE)
        st.rerun()

import streamlit as st
import pandas as pd
from datetime import datetime
import os

st.set_page_config(page_title="Meu App Financeiro", page_icon="💰")

DB_FILE = "meus_gastos.csv"

# Inicializar arquivo com a estrutura completa
if not os.path.exists(DB_FILE):
    df = pd.DataFrame(columns=["Data", "Valor", "Detalhes", "Categoria", "Quinzena", "Tipo", "Status"])
    df.to_csv(DB_FILE, index=False)

def carregar_dados():
    return pd.read_csv(DB_FILE)

df = carregar_dados()

# --- LÓGICA DE SALDO ---
# Entradas totais (Renda)
total_entradas = df[df["Tipo"] == "Entrada"]["Valor"].sum()
# Saídas que já foram marcadas como PAGAS
total_saidas_pagas = df[(df["Tipo"] == "Saída") & (df["Status"] == "Pago")]["Valor"].sum()
# Contas que ainda vão vencer (Lançamentos Futuros / Pendentes)
total_pendente = df[(df["Tipo"] == "Saída") & (df["Status"] == "Pendente")]["Valor"].sum()

# Cálculo do saldo atual disponível
saldo_atual = total_entradas - total_saidas_pagas

# --- INTERFACE: TOPO DO APP ---
st.title("💸 Financeiro Pessoal")

# Exibição dos cards de resumo
col_a, col_b = st.columns(2)
with col_a:
    st.metric("Saldo Atual", f"R$ {saldo_atual:,.2f}")
with col_b:
    st.metric("A Pagar (Futuro)", f"R$ {total_pendente:,.2f}", delta_color="inverse")

st.divider()

# --- FORMULÁRIO DE LANÇAMENTO ---
with st.expander("➕ Novo Lançamento / Lembrete", expanded=False):
    tipo = st.radio("Tipo de Operação", ["Saída", "Entrada"], horizontal=True)
    
    valor = st.number_input("Valor (R$)", min_value=0.0, format="%.2f")
    detalhes = st.text_input("Descrição (ex: Salário, Aluguel, Luz)")
    
    c1, c2 = st.columns(2)
    with c1:
        categoria = st.selectbox("Categoria", ["ESSENCIAL", "PESSOAL", "RESERVA", "OUTROS", "CARTÃO LÁYLA", "RENDA"])
    with c2:
        # Atualizado para Quinzenas conforme solicitado
        quinzena = st.selectbox("Período", ["1ª Quinzena", "2ª Quinzena"])
    
    # Lógica de Status: Se for saída, pode ser pendente (futuro). Se for entrada, assume-se pago.
    status = "Pago"
    if tipo == "Saída":
        ja_pago = st.checkbox("Já foi pago?", value=True)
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
        st.success("Registrado com sucesso!")
        st.rerun()

# --- VISUALIZAÇÃO E ABAS ---
tab1, tab2 = st.tabs(["🗓️ Futuro / Lembretes", "📋 Histórico Geral"])

with tab1:
    st.subheader("Contas a Pagar")
    pendentes = df[(df["Status"] == "Pendente") & (df["Tipo"] == "Saída")]
    if not pendentes.empty:
        # Exibe apenas o que é importante para lembrete
        st.table(pendentes[["Quinzena", "Detalhes", "Valor", "Categoria"]])
    else:
        st.info("Você não tem lançamentos futuros pendentes.")

with tab2:
    st.subheader("Todos os Registros")
    if not df.empty:
        # Mostra o histórico invertido (mais recente primeiro)
        st.dataframe(df.iloc[::-1], use_container_width=True)
    else:
        st.write("Nenhum dado cadastrado.")

# Sidebar para funções extras
if st.sidebar.button("🗑️ Limpar Todos os Dados"):
    if os.path.exists(DB_FILE):
        os.remove(DB_FILE)
        st.rerun()

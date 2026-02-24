import streamlit as st
import pandas as pd
from datetime import datetime
import os

st.set_page_config(page_title="Meu App Financeiro", page_icon="💰")

DB_FILE = "meus_gastos.csv"

# Estrutura com Data de Vencimento e Data de Registro
if not os.path.exists(DB_FILE):
    df = pd.DataFrame(columns=["Data_Registro", "Vencimento", "Valor", "Detalhes", "Categoria", "Quinzena", "Tipo", "Status"])
    df.to_csv(DB_FILE, index=False)

def carregar_dados():
    df_load = pd.read_csv(DB_FILE)
    if "Vencimento" in df_load.columns:
        df_load["Vencimento"] = pd.to_datetime(df_load["Vencimento"], errors='coerce')
    return df_load

df = carregar_dados()

# --- CÁLCULOS ---
total_entradas = df[df["Tipo"] == "Entrada"]["Valor"].sum()
total_saidas_pagas = df[(df["Tipo"] == "Saída") & (df["Status"] == "Pago")]["Valor"].sum()
total_pendente = df[(df["Tipo"] == "Saída") & (df["Status"] == "Pendente")]["Valor"].sum()
saldo_atual = total_entradas - total_saidas_pagas

# --- INTERFACE ---
st.title("💸 Controle Financeiro Pró")

c1, c2 = st.columns(2)
with c1:
    st.metric("Saldo Atual (em conta)", f"R$ {saldo_atual:,.2f}")
with c2:
    st.metric("Total a Pagar (Futuro)", f"R$ {total_pendente:,.2f}", delta_color="inverse")

st.divider()

# --- FORMULÁRIO ---
with st.expander("➕ Novo Lançamento ou Lembrete Futuro", expanded=False):
    tipo = st.radio("Tipo", ["Saída", "Entrada"], horizontal=True)
    
    valor = st.number_input("Valor (R$)", min_value=0.0, format="%.2f")
    detalhes = st.text_input("Descrição (ex: Aluguel, Internet, Salário)")
    
    col1, col2 = st.columns(2)
    with col1:
        categoria = st.selectbox("Categoria", ["ESSENCIAL", "PESSOAL", "RESERVA", "OUTROS", "CARTÃO LÁYLA", "RENDA"])
    with col2:
        quinzena = st.selectbox("Quinzena Referente", ["1ª Quinzena", "2ª Quinzena"])
    
    status = "Pago"
    vencimento = None
    
    if tipo == "Saída":
        opcao_gasto = st.radio("Status do Gasto", ["Já paguei", "Lançamento Futuro (Lembrete)"], horizontal=True)
        if opcao_gasto == "Lançamento Futuro (Lembrete)":
            status = "Pendente"
            vencimento = st.date_input("Data de Vencimento", datetime.now())
        else:
            status = "Pago"

    if st.button("SALVAR REGISTRO", use_container_width=True):
        nova_linha = {
            "Data_Registro": datetime.now().strftime("%d/%m/%Y"),
            "Vencimento": vencimento if vencimento else datetime.now().date(),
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

# --- VISUALIZAÇÃO ---
tab1, tab2 = st.tabs(["🗓️ Lembretes / Futuros", "📋 Histórico Geral"])

with tab1:
    st.subheader("Próximos Pagamentos")
    # Filtra apenas saídas pendentes e ordena pela data de vencimento
    pendentes = df[(df["Status"] == "Pendente")].sort_values(by="Vencimento")
    
    if not pendentes.empty:
        for _, row in pendentes.iterrows():
            dias_restantes = (row['Vencimento'].date() - datetime.now().date()).days
            cor = "red" if dias_restantes < 0 else "orange"
            
            st.warning(f"""
            **{row['Detalhes']}** 💰 Valor: R$ {row['Valor']:.2f} | 📅 Vence em: {row['Vencimento'].strftime('%d/%m/%Y')}  
            *{row['Quinzena']} - Categoria: {row['Categoria']}*
            """)
    else:
        st.info("Tudo em dia! Nenhum lançamento futuro encontrado.")

with tab2:
    st.subheader("Histórico Completo")
    st.dataframe(df.sort_index(ascending=False), use_container_width=True)

if st.sidebar.button("🗑️ Limpar Tudo"):
    if os.path.exists(DB_FILE):
        os.remove(DB_FILE)
        st.rerun()

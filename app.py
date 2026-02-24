import streamlit as st
import pandas as pd
from datetime import datetime
import os

st.set_page_config(page_title="Meu App Financeiro", page_icon="💰")

DB_FILE = "meus_gastos.csv"

# 1. Definimos exatamente quais colunas o app PRECISA ter
COLUNAS = ["Data_Registro", "Vencimento", "Valor", "Detalhes", "Categoria", "Quinzena", "Tipo", "Status"]

# Criar arquivo novo se não existir ou se estiver vazio
if not os.path.exists(DB_FILE) or os.stat(DB_FILE).st_size == 0:
    df_init = pd.DataFrame(columns=COLUNAS)
    df_init.to_csv(DB_FILE, index=False)

def carregar_dados():
    try:
        df_load = pd.read_csv(DB_FILE)
        # Garantir que todas as colunas existam (evita o KeyError)
        for col in COLUNAS:
            if col not in df_load.columns:
                df_load[col] = None
        
        # Converter datas com segurança
        df_load["Vencimento"] = pd.to_datetime(df_load["Vencimento"], errors='coerce')
        return df_load
    except:
        return pd.DataFrame(columns=COLUNAS)

df = carregar_dados()

# --- CÁLCULOS ---
# Tratamos valores vazios como 0 para não dar erro no cálculo
df['Valor'] = pd.to_numeric(df['Valor'], errors='coerce').fillna(0)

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
    vencimento_selecionado = datetime.now().date()
    
    if tipo == "Saída":
        opcao_gasto = st.radio("Status do Gasto", ["Já paguei", "Lançamento Futuro (Lembrete)"], horizontal=True)
        if opcao_gasto == "Lançamento Futuro (Lembrete)":
            status = "Pendente"
            vencimento_selecionado = st.date_input("Data de Vencimento", datetime.now())
        else:
            status = "Pago"

    if st.button("SALVAR REGISTRO", use_container_width=True):
        nova_linha = {
            "Data_Registro": datetime.now().strftime("%d/%m/%Y"),
            "Vencimento": vencimento_selecionado,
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
    # Filtragem segura: remove datas nulas antes de ordenar
    pendentes = df[df["Status"] == "Pendente"].copy()
    
    if not pendentes.empty:
        pendentes = pendentes.sort_values(by="Vencimento")
        for _, row in pendentes.iterrows():
            # Cálculo de dias para o vencimento
            venc_dt = row['Vencimento'].date() if isinstance(row['Vencimento'], datetime) else row['Vencimento']
            hoje = datetime.now().date()
            dias_restantes = (venc_dt - hoje).days
            
            label_data = venc_dt.strftime('%d/%m/%Y')
            if dias_restantes < 0:
                st.error(f"🚨 **ATRASADO:** {row['Detalhes']} - R$ {row['Valor']:.2f} (Venceu em {label_data})")
            elif dias_restantes <= 2:
                st.warning(f"⚠️ **VENCE LOGO:** {row['Detalhes']} - R$ {row['Valor']:.2f} (Vence em {label_data})")
            else:
                st.info(f"📅 **FUTURO:** {row['Detalhes']} - R$ {row['Valor']:.2f} (Vence em {label_data})")
    else:
        st.write("Nenhum lançamento futuro pendente.")

with tab2:
    st.subheader("Histórico Completo")
    # Exibe o histórico formatando a data de vencimento para aparecer bonitinho
    df_display = df.copy()
    df_display['Vencimento'] = df_display['Vencimento'].dt.strftime('%d/%m/%Y')
    st.dataframe(df_display.iloc[::-1], use_container_width=True)

if st.sidebar.button("🗑️ Limpar Tudo"):
    if os.path.exists(DB_FILE):
        os.remove(DB_FILE)
        st.rerun()

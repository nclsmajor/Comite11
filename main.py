import streamlit as st
import pandas as pd
from datetime import datetime
import segno
from io import BytesIO
import socket
import uuid
import gspread
from oauth2client.service_account import ServiceAccountCredentials

# --- CONFIGURAÇÃO INICIAL ---
st.set_page_config(page_title="Comitê 11 - Frequência", page_icon="💙", layout="wide")


# --- CONEXÃO COM GOOGLE SHEETS (BANCO DE DADOS) ---
def get_db_connection():
    # Define o escopo das permissões
    scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]

    # Pega as credenciais dos "Segredos" do Streamlit (Configuraremos isso no site depois)
    creds_dict = st.secrets["gcp_service_account"]
    creds = ServiceAccountCredentials.from_json_keyfile_dict(creds_dict, scope)

    client = gspread.authorize(creds)
    # Abre a planilha pelo nome exato
    sheet = client.open("Comite11_DB")
    return sheet


# --- FUNÇÕES DE BANCO DE DADOS (ADAPTADAS PARA PLANILHA) ---
def add_frequencia(nome, data, turno, timestamp):
    sheet = get_db_connection()
    ws = sheet.worksheet("Frequencia")
    # Gera um ID baseado no número de linhas + 1
    next_id = len(ws.get_all_values())
    ws.append_row([next_id, nome, data, turno, str(timestamp)])


def get_frequencia(data_filtro=None):
    sheet = get_db_connection()
    ws = sheet.worksheet("Frequencia")
    data = ws.get_all_records()
    df = pd.DataFrame(data)

    if df.empty: return df

    # Filtra se houver data
    if data_filtro:
        df = df[df['data_completa'] == data_filtro]

    # Ordena por ID decrescente (se houver dados)
    if not df.empty:
        df = df.sort_values(by='id', ascending=False)

    return df


def delete_frequencia(id_para_excluir):
    sheet = get_db_connection()
    ws = sheet.worksheet("Frequencia")
    # Busca a célula que contém o ID
    cell = ws.find(str(id_para_excluir))
    if cell:
        ws.delete_rows(cell.row)
        return True
    return False


def gerar_token_novo():
    sheet = get_db_connection()
    ws = sheet.worksheet("Tokens")
    # Limpa tokens antigos (Define ativo=0 em todos - ou limpa a planilha para simplificar)
    # Na planilha, simplificamos limpando tudo e pondo o novo, já que só 1 vale.
    ws.clear()
    ws.append_row(["token", "ativo", "criado_em"])  # Recria cabeçalho

    novo_token = str(uuid.uuid4())
    ws.append_row([novo_token, 1, str(datetime.now())])
    return novo_token


def validar_token(token_url):
    if not token_url: return False
    sheet = get_db_connection()
    ws = sheet.worksheet("Tokens")
    records = ws.get_all_records()

    # Procura o token ativo
    for row in records:
        if row['token'] == token_url and row['ativo'] == 1:
            return True
    return False


# --- FUNÇÃO IP (Não funciona na nuvem, mas mantemos para o link genérico) ---
def get_base_url():
    # Na nuvem, o link não é localhost. O Streamlit fornece o link real.
    # Mas para o QR Code funcionar, usaremos o link do site quando estiver online.
    # Por enquanto, deixamos dinâmico ou você pode por o link final do seu site aqui.
    return "https://comite11-gestao.streamlit.app"  # Exemplo, você mudará isso depois


# --- CSS MANTIDO (SEU DESIGN APROVADO) ---
st.markdown("""
    <style>
    .stApp { background-color: #0047bb; color: white; }
    .header-box { background-color: #002a70; padding: 40px; border-radius: 20px; text-align: center; margin-bottom: 40px; border: 2px solid #4a7eff; box-shadow: 0 10px 30px rgba(0,0,0,0.3); }
    .header-box h1 { color: white !important; font-size: 2.5rem !important; font-weight: 900 !important; margin: 0 !important; text-transform: uppercase; letter-spacing: 2px; }
    .header-box h3 { color: #a6c5ff !important; font-size: 1.2rem !important; margin-top: 10px !important; font-weight: normal !important; }
    div[data-baseweb="base-input"], div[data-baseweb="input"] { background-color: #ffffff !important; border: 2px solid #9dbaf0 !important; border-radius: 12px !important; padding: 0px !important; height: 55px !important; display: flex; align-items: center; }
    .stTextInput input, .stNumberInput input, .stDateInput input { background-color: transparent !important; border: none !important; color: #000000 !important; font-weight: 700 !important; font-size: 18px !important; height: 100% !important; line-height: 55px !important; padding-left: 15px !important; margin: 0 !important; }
    div[data-baseweb="select"] { background-color: #262730 !important; border: 2px solid #9dbaf0 !important; border-radius: 12px !important; height: 55px !important; display: flex; align-items: center; }
    div[data-baseweb="select"] div { color: white !important; font-weight: bold !important; font-size: 18px !important; }
    div[data-baseweb="select"] svg { fill: white !important; stroke: white !important; }
    button[aria-label="Password visibility"] { display: none !important; }
    div[data-testid="stForm"] { background-color: rgba(255, 255, 255, 0.95); padding: 40px; border-radius: 20px; box-shadow: 0 15px 40px rgba(0,0,0,0.4); max-width: 500px; margin: 0 auto; }
    div[data-testid="stFormSubmitButton"] { display: flex !important; justify-content: center !important; }
    div[data-testid="stFormSubmitButton"] > button { width: 35rem !important; height: 3.8rem !important; margin-top: 1.2rem !important; margin-bottom: 1rem !important; background: linear-gradient(90deg, #0047bb, #002a70) !important; border: none !important; border-radius: 2.2rem !important; font-size: 1.05rem !important; font-weight: 700 !important; box-shadow: 0 0.7rem 1.4rem rgba(0,0,0,0.28) !important; transition: transform 0.15s ease, background 0.15s ease !important; }
    div[data-testid="stFormSubmitButton"] > button p { color: white !important; }
    div[data-testid="stFormSubmitButton"] > button:hover { transform: scale(1.04) !important; background: linear-gradient(90deg, #00358a, #001a50) !important; }
    .stButton > button { background: linear-gradient(to bottom, #ffffff, #f0f2f6) !important; color: #0047bb !important; font-weight: 900; border-radius: 2.2rem !important; border: none; height: 60px; width: 100%; font-size: 1.3rem; box-shadow: 0 0.7rem 1.4rem rgba(0,0,0,0.15) !important; transition: transform 0.15s ease, background 0.15s ease, box-shadow 0.15s ease !important; }
    .stButton > button:hover { transform: scale(1.04) !important; background: linear-gradient(to bottom, #f8f9fa, #e9ecef) !important; box-shadow: 0 1rem 2rem rgba(0,0,0,0.2) !important; }
    div[data-testid="stForm"] label, div[data-testid="stForm"] p, div[data-testid="stForm"] span, div[data-testid="stForm"] div, div[data-testid="stForm"] h1, div[data-testid="stForm"] h2, div[data-testid="stForm"] h3, div[data-testid="stForm"] h4 { color: rgb(0, 71, 187) !important; }
    div[data-testid="stForm"] input { color: #000000 !important; }
    div[data-testid="stForm"] button p { color: white !important; }
    div[data-testid="stForm"] div[data-baseweb="select"] div { color: white !important; }
    .safe-text { text-align: center; color: rgb(0, 71, 187); font-size: 0.9rem; margin-top: 25px; font-weight: bold; display: flex; justify-content: center; align-items: center; gap: 5px; }
    .stDataFrame { background-color: white; border-radius: 10px; padding: 10px; color: black; }
    .stMarkdown h1 a, .stMarkdown h2 a, .stMarkdown h3 a, a.anchor-link, div[data-testid="InputInstructions"] { display: none !important; }
    #MainMenu, footer, header {visibility: hidden;}
    @media only screen and (max-width: 600px) { .header-box { padding: 20px; margin-bottom: 20px; } .header-box h1 { font-size: 1.5rem !important; } .stTextInput input { font-size: 16px !important; } div[data-testid="stForm"] .stButton > button { width: 85% !important; } }
    </style>
    """, unsafe_allow_html=True)

# --- VARIÁVEIS DE TEMPO ---
agora = datetime.now()
data_sql = agora.strftime("%d/%m/%Y")
turno_atual = "Manhã" if agora.hour < 12 else "Tarde"
params = st.query_params
token_url = params.get("acesso", None)

# =========================================================
# MODO 1: FORMULÁRIO (VIA QR CODE VÁLIDO)
# =========================================================
if token_url and token_url != "admin":
    # Verificação de segurança conectada à planilha
    if validar_token(token_url):
        st.markdown("<h2 style='text-align: center; color: white; margin-bottom: 5px;'>FORMULÁRIO</h2>",
                    unsafe_allow_html=True)
        st.markdown(
            f"<p style='text-align: center; color: white; margin-top: 0;'>Lista de presença obrigatória do COMITÊ do 11</p>",
            unsafe_allow_html=True)
        st.markdown(
            '<div style="background-color: rgba(255,255,255,0.1); padding: 20px; border-radius: 15px; margin-top: 10px;">',
            unsafe_allow_html=True)

        with st.form("form_frequencia", clear_on_submit=True):
            p_nome = st.text_input("Primeiro Nome:")
            s_nome = st.text_input("Sobrenome:")
            preposicao = "na" if turno_atual in ["Manhã", "Tarde"] else "no"
            mensagem = f"Declaro presença {preposicao} {turno_atual} do dia {data_sql}."
            st.markdown(
                f"<div style='background-color: rgba(0,0,0,0.2); padding: 10px; border-radius: 8px; margin: 15px 0;'>{mensagem}</div>",
                unsafe_allow_html=True)
            confirmado = st.checkbox("Eu confirmo.")
            enviar = st.form_submit_button("ENVIAR PRESENÇA ➜")

            if enviar:
                if p_nome and s_nome and confirmado:
                    nome_final = f"{p_nome.strip().upper()} {s_nome.strip().upper()}"
                    try:
                        add_frequencia(nome_final, data_sql, turno_atual, agora)
                        st.success(f"REGISTRADO! Obrigado pelo trabalho, {p_nome}.")
                        st.balloons()
                    except Exception as e:
                        st.error("Erro de conexão. Tente novamente.")
                else:
                    st.warning("⚠️ Preencha nome, sobrenome e confirme.")
        st.markdown('</div>', unsafe_allow_html=True)
    else:
        st.error("⛔ LINK EXPIRADO")
        st.info("Solicite um novo QR Code ao coordenador.")

# =========================================================
# MODO 2: PAINEL DE GESTÃO (ADMIN)
# =========================================================
else:
    st.markdown("""<div class="header-box"><h1>PAINEL DE GESTÃO</h1><h3>COMITÊ DO 11ㅤ | ㅤCOORDENAÇÃO</h3></div>""",
                unsafe_allow_html=True)
    c_vazia1, c_centro, c_vazia2 = st.columns([1, 1.5, 1])

    with c_centro:
        if 'logado' not in st.session_state:
            with st.form("login_form"):
                st.markdown(
                    "<h4 style='text-align:center; color:#0047bb; margin-bottom:5px; font-weight:bold;'>AUTENTICAÇÃO</h4>",
                    unsafe_allow_html=True)
                senha = st.text_input("Senha de Acesso:", type="password", placeholder="Digite sua senha...")
                btn_login = st.form_submit_button("ENTRAR")
                st.markdown('<div class="safe-text">🔒 Acesso Seguro e Criptografado</div>', unsafe_allow_html=True)

            if btn_login:
                if senha == "112026":
                    st.session_state['logado'] = True
                    st.rerun()
                else:
                    st.error("Senha incorreta.")

    if st.session_state.get('logado'):
        st.divider()
        st.success("✅ Coordenador Autenticado (Conectado ao Google Sheets)")
        tab1, tab2, tab3 = st.tabs(["📊 RELATÓRIOS", "🗑️ EDITAR LISTA", "📱 GERAR QR CODE"])

        # ABA 1
        with tab1:
            try:
                data_filtro = st.date_input("📅 Filtrar Data:", agora)
                data_str = data_filtro.strftime("%d/%m/%Y")
                df_dia = get_frequencia(data_str)

                c1, c2 = st.columns(2)
                c1.metric("Data", data_str)
                c2.metric("Total", len(df_dia) if not df_dia.empty else 0)

                if not df_dia.empty:
                    st.dataframe(df_dia, use_container_width=True)
                else:
                    st.info("Sem registros.")
            except Exception as e:
                st.error(f"Erro ao carregar dados: {e}")

        # ABA 2
        with tab2:
            st.markdown("### Gerenciar")
            col_date, col_x = st.columns([1, 2])
            with col_date:
                data_edit = st.date_input("Data:", agora, key="dt_edit")
                d_str = data_edit.strftime("%d/%m/%Y")

            df_edit = get_frequencia(d_str)
            if not df_edit.empty:
                st.dataframe(df_edit[['id', 'nome_completo', 'turno']], use_container_width=True)
            else:
                st.warning("Lista vazia.")

            c_add, c_del = st.columns(2)
            with c_add:
                st.markdown("#### Adicionar")
                with st.form("add"):
                    n1 = st.text_input("Nome")
                    n2 = st.text_input("Sobrenome")
                    t = st.selectbox("Turno", ["Manhã", "Tarde"])
                    if st.form_submit_button("SALVAR"):
                        nm = f"{n1.strip().upper()} {n2.strip().upper()}"
                        add_frequencia(nm, d_str, t, datetime.now())
                        st.success("Adicionado!")
                        st.rerun()
            with c_del:
                st.markdown("#### Excluir")
                with st.form("del"):
                    id_del = st.number_input("ID:", step=1)
                    if st.form_submit_button("APAGAR"):
                        if delete_frequencia(id_del):
                            st.success("Removido!")
                            st.rerun()
                        else:
                            st.error("ID não encontrado.")

        # ABA 3
        with tab3:
            st.markdown("### 🔗 Link de Acesso Único")
            if st.button("🔄 CRIAR NOVO QR CODE"):
                try:
                    token = gerar_token_novo()
                    # ATENÇÃO: Aqui usamos o URL do App real quando fizer deploy
                    # Por enquanto, usa o local ou um placeholder
                    base_url = "https://comite11-frequencia.streamlit.app/"  # VAMOS MUDAR ISSO NO FINAL
                    link = f"{base_url}/?acesso={token}"

                    qr = segno.make(link)
                    buf = BytesIO()
                    qr.save(buf, kind='png', scale=8, light="white", dark="#0047bb")
                    st.image(buf.getvalue(), width=350)
                    st.success("Novo código ativo!")
                    st.markdown(
                        f"<p style='text-align: center; color: white; font-weight: bold; margin-top: 10px;'>{link}</p>",
                        unsafe_allow_html=True)
                except Exception as e:

                    st.error(f"Erro ao gerar: {e}")

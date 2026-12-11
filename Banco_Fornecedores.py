import pandas as pd
import streamlit as st
import unicodedata
import re
from datetime import datetime

# =====================================================
# CONFIGURAÇÃO
# =====================================================

data_atualizacao = datetime(2026, 12, 10)

# =====================================================
# CARREGAR BASE
# =====================================================

@st.cache_data
def carregar_dados():
    return pd.read_csv("Banco_de_Dados_Contatos_Cartoes.csv")

df = carregar_dados()

# =====================================================
# NORMALIZAR TEXTO
# =====================================================

def normalizar_texto(texto):
    texto = str(texto).lower()
    texto = unicodedata.normalize("NFD", texto)
    texto = texto.encode("ascii", "ignore").decode("utf-8")
    texto = re.sub(r"[^\w\s]", "", texto)
    return texto.strip()

# =====================================================
# VERIFICAR BASE
# =====================================================

def verificar_base():

    hoje = datetime.today()

    dias = (hoje - data_atualizacao).days

    return dias > 180, dias

# =====================================================
# FORMATAR LINHA PARA EXCEL
# =====================================================

def formatar_linha_excel(linha):

    return (
        f"{linha['Nome empresa']}\t"
        f"{linha['Segmento']}\t"
        f"{linha['Contato']}\t"
        f"{linha['Cargo']}\t"
        f"{linha['Email']}\t"
        f"{linha['Telefone']}"
    )

# =====================================================
# BUSCA
# =====================================================

def buscar_contatos(busca):

    if not busca or busca.strip() == "":
        return "⚠️ Digite uma busca válida."

    busca = normalizar_texto(busca)

    if "atualizacao" in busca:

        desatualizado, dias = verificar_base()

        data_formatada = data_atualizacao.strftime("%d/%m/%Y")

        if desatualizado:

            return (
                f"📅 Última atualização: {data_formatada}\n\n"
                f"<span style='color:red;font-weight:bold;'>"
                f"⚠️ Base desatualizada há {dias} dias."
                f"</span>"
            )

        return (
            f"📅 Última atualização: {data_formatada}\n\n"
            f"<span style='color:green;font-weight:bold;'>"
            f"✅ Base dentro do prazo."
            f"</span>"
        )

    mascara = pd.Series(False, index=df.index)

    for coluna in df.columns:

        mascara |= (
            df[coluna]
            .fillna("")
            .astype(str)
            .str.lower()
            .apply(normalizar_texto)
            .str.contains(busca, na=False)
        )

    resultado = df[mascara]

    if resultado.empty:
        return {
            "status": "nao_encontrado"
        }

    return {
        "status": "encontrado",
        "df": resultado
    }

# =====================================================
# CABEÇALHO
# =====================================================

st.markdown(
    """
    <h1 style='text-align:center;color:#1f77b4;'>
    📇 Banco de Contatos de Fornecedores
    </h1>
    """,
    unsafe_allow_html=True
)

st.markdown(
    """
    <h3 style='text-align:center;color:gray;'>
    🔍 Consulta Inteligente de Empresas e Contatos
    </h3>
    """,
    unsafe_allow_html=True
)

st.divider()

# =====================================================
# EXEMPLOS
# =====================================================

st.markdown(
    "<p style='color:gray;'>💡 Exemplos de busca:</p>",
    unsafe_allow_html=True
)

exemplos = [
    "painéis",
    "automação",
    "engenheiro",
    "comprador",
    "3dlab"
]

cols = st.columns(len(exemplos))

for i, exemplo in enumerate(exemplos):

    with cols[i]:

        if st.button(exemplo, key=f"chip_{i}"):

            st.session_state.ultima_busca = exemplo
            st.session_state.ultima_resposta = buscar_contatos(exemplo)

            st.rerun()

# =====================================================
# SESSION STATE
# =====================================================

if "ultima_busca" not in st.session_state:
    st.session_state.ultima_busca = None

if "ultima_resposta" not in st.session_state:
    st.session_state.ultima_resposta = None

# =====================================================
# CHAT INPUT
# =====================================================

prompt = st.chat_input(
    "Digite empresa, segmento, contato, cargo, telefone ou e-mail..."
)

if prompt:

    st.session_state.ultima_busca = prompt
    st.session_state.ultima_resposta = buscar_contatos(prompt)

# =====================================================
# MOSTRAR PERGUNTA
# =====================================================

if st.session_state.ultima_busca:

    with st.chat_message("user"):

        st.markdown(
            st.session_state.ultima_busca
        )

# =====================================================
# MOSTRAR RESPOSTA
# =====================================================

resposta = st.session_state.ultima_resposta

if resposta:

    with st.chat_message("assistant"):

        if isinstance(resposta, str):

            st.markdown(
                resposta,
                unsafe_allow_html=True
            )

        elif resposta["status"] == "nao_encontrado":

            st.error(
                "❌ Nenhum contato encontrado."
            )

        elif resposta["status"] == "encontrado":

            desatualizado, dias = verificar_base()

            if desatualizado:

                st.markdown(
                    f"""
                    <div style='color:red;font-weight:bold'>
                    ⚠️ Base desatualizada há {dias} dias.
                    </div>
                    """,
                    unsafe_allow_html=True
                )

            else:

                st.markdown(
                    """
                    <div style='color:green;font-weight:bold'>
                    ✅ Base dentro do prazo.
                    </div>
                    """,
                    unsafe_allow_html=True
                )

            st.markdown(
                f"✅ {len(resposta['df'])} registro(s) encontrado(s)"
            )

            st.divider()

            for _, linha in resposta["df"].iterrows():

                st.markdown(
                    f"🏢 **Empresa:** {linha['Nome empresa']}"
                )

                st.markdown(
                    f"📂 **Segmento:** {linha['Segmento']}"
                )

                st.markdown(
                    f"👤 **Contato:** {linha['Contato']}"
                )

                st.markdown(
                    f"💼 **Cargo:** {linha['Cargo']}"
                )

                st.markdown(
                    f"📞 **Telefone:** {linha['Telefone']}"
                )

                linha_excel = formatar_linha_excel(linha)

                st.text_area(
                    "📋 Copiar linha para Excel:",
                    value=linha_excel,
                    key=f"copy_{linha.name}",
                    height=90
                )

                st.divider()

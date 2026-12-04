"""Interface simples em Streamlit para testadores externos.
Rodar com: streamlit run ui/streamlit_app.py (a partir da RAIZ do projeto)
"""
import io
import re
import sys
import time
from pathlib import Path

# O Streamlit coloca a pasta deste script (ui/) no sys.path, não a raiz do
# projeto — por isso "import app.xxx" falha com ModuleNotFoundError mesmo
# rodando o comando a partir da raiz. Esta linha resolve isso em qualquer SO.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import streamlit as st
from app.main import responder

st.set_page_config(page_title="Licite Mais", layout="wide", initial_sidebar_state="expanded")
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');

    :root {
        color-scheme: light;
        --ink: #192a20;
        --muted: #5d6c62;
        --line: #e3e9e1;
        --paper: #f3f5ef;
        --green: #205b3b;
        --green-deep: #173f2b;
    }

    html, body, .stApp, [class*="css"] {
        font-family: "DM Sans", sans-serif;
        color: var(--ink);
    }

    /* Fundo principal exatamente como o HTML */
    .stApp {
        background:
            radial-gradient(ellipse at 88% 20%, rgba(255,255,255,.78), transparent 33rem),
            radial-gradient(ellipse at 12% 100%, rgba(207,227,194,.35), transparent 36rem),
            linear-gradient(145deg, #f2f7ef 0%, #eaf2e6 100%);
    }
    .block-container { max-width: 1020px; padding-top: 2.2rem; }

    /* Alinha a barra de pergunta exatamente à largura da área do chat */
    [data-testid="stBottomBlockContainer"] {
        max-width: 1020px !important;
        margin: 0 auto !important;
        padding-left: 1rem !important;
        padding-right: 1rem !important;
    }

    /* Remove a barra preta do topo do Streamlit */
    header[data-testid="stHeader"] {
        background: transparent !important;
        color: var(--ink) !important;
    }
    header[data-testid="stHeader"] button,
    header[data-testid="stHeader"] svg {
        color: var(--ink) !important;
        fill: currentColor;
    }

    /* Sidebar verde institucional igual ao aside do HTML */
    section[data-testid="stSidebar"] {
        background:
            radial-gradient(ellipse at 12% 0%, rgba(84,135,85,.27), transparent 38%),
            linear-gradient(165deg, #1d4b32 0%, #173d2b 55%, #133524 100%);
        border-right: 1px solid rgba(255,255,255,.08);
        color: #f3f7ef;
    }
    section[data-testid="stSidebar"] * { color: #f3f7ef; }
    section[data-testid="stSidebar"] button,
    section[data-testid="stSidebar"] svg { color: #f3f7ef !important; }
    section[data-testid="stSidebar"] [data-testid="stExpander"] {
        border: 1px solid rgba(238,243,234,.14) !important;
        border-radius: 10px !important;
        background: rgba(255,255,255,.04) !important;
        margin-bottom: 8px;
    }
    section[data-testid="stSidebar"] [data-testid="stExpander"] details,
    section[data-testid="stSidebar"] [data-testid="stExpander"] summary,
    section[data-testid="stSidebar"] [data-testid="stExpander"] summary:hover,
    section[data-testid="stSidebar"] [data-testid="stExpander"] summary:focus,
    section[data-testid="stSidebar"] [data-testid="stExpander"] details[open] > summary {
        background: transparent !important;
        color: #eef3ea !important;
    }
    section[data-testid="stSidebar"] [data-testid="stExpander"] summary:hover {
        background: rgba(255,255,255,.06) !important;
    }
    section[data-testid="stSidebar"] [data-testid="stExpander"] summary {
        font-size: 0.85rem; font-weight: 600;
    }

    /* Remove a faixa preta da base e estiliza a caixa de pergunta como o .composer do HTML */
    [data-testid="stBottom"],
    [data-testid="stBottom"] > div,
    [data-testid="stBottomBlockContainer"] {
        background: linear-gradient(0deg, #eef4ea 70%, rgba(238,244,234,0)) !important;
    }
    [data-testid="stChatInput"] {
        background: transparent !important;
    }
    [data-testid="stChatInput"] > div {
        background: rgba(255,255,255,0.97) !important;
        border: 1px solid #dfe7dd !important;
        border-radius: 17px !important;
        box-shadow: 0 14px 38px rgba(34,54,38,.10), 0 3px 8px rgba(34,54,38,.035) !important;
    }
    [data-testid="stChatInput"] textarea,
    [data-testid="stChatInput"] input {
        color: var(--ink) !important;
        background: transparent !important;
        caret-color: var(--green) !important;
    }
    [data-testid="stChatInput"] textarea::placeholder {
        color: #929d93 !important;
    }
    [data-testid="stChatInput"] span,
    [data-testid="stChatInput"] p {
        color: var(--ink) !important;
    }
    [data-testid="stChatInput"] button svg {
        color: #516357 !important;
    }
    [data-testid="stChatInputSubmitButton"],
    [data-testid="stChatInputSubmitButton"]:disabled {
        background: linear-gradient(135deg, #286b46, #1d5738) !important;
        color: #ffffff !important;
        border-radius: 11px !important;
        opacity: 1 !important;
    }
    [data-testid="stChatInputSubmitButton"] svg,
    [data-testid="stChatInputSubmitButton"] svg * {
        color: #ffffff !important;
        fill: #ffffff !important;
        opacity: 1 !important;
    }

    /* Remove os ícones de usuário e robô */
    [data-testid^="stChatMessageAvatar"] { display: none !important; }
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) {
        margin-right: auto; max-width: 85%; width: fit-content;
        background: rgba(255,255,255,0.96); border: 1px solid #e3e9e1;
        border-radius: 4px 15px 15px 15px; padding: 0.75rem 1.05rem;
        box-shadow: 0 5px 18px rgba(34,60,41,.035);
    }
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) {
        margin-left: auto; max-width: 78%; width: fit-content;
        background: linear-gradient(135deg, #286b46, #1d5738);
        border: 1px solid #205b3b; border-radius: 15px 4px 15px 15px;
        padding: 0.75rem 1.05rem; color: #ffffff !important;
        box-shadow: 0 6px 18px rgba(32,91,59,.13);
    }
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) * {
        color: #ffffff !important;
    }
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) h1,
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) h2,
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) h3,
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) h4,
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) h5,
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) h6,
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) p,
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) li,
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) td,
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) th,
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) strong,
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) em,
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) span,
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) blockquote,
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) summary {
        color: var(--ink) !important;
    }
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) code {
        background: #eef4ec !important;
        color: var(--green-deep) !important;
    }
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) table,
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) th,
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) td {
        border-color: #d7e2d3 !important;
        background: transparent !important;
    }
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) th {
        background: #f3f7f1 !important;
    }
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) a {
        color: var(--green) !important;
    }
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) [data-testid="stExpander"] {
        border: 1px solid #d7e2d3 !important;
        border-radius: 10px !important;
        background: #f7faf5 !important;
    }
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) [data-testid="stExpander"] details,
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) [data-testid="stExpander"] summary,
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) [data-testid="stExpander"] summary:focus,
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) [data-testid="stExpander"] details[open] > summary {
        background: #f3f7f1 !important;
        color: var(--ink) !important;
    }
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) [data-testid="stExpander"] summary:hover {
        background: #eaf1e7 !important;
        color: var(--ink) !important;
    }
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) [data-testid="stExpander"] summary svg {
        color: var(--ink) !important;
        fill: currentColor !important;
    }

    /* Hero inicial */
    .st-key-licite_welcome {
        min-height: calc(100vh - 190px);
        display: flex;
        flex-direction: column;
        justify-content: center;
    }
    .licite-hero-title {
        font-family: "Manrope", sans-serif;
        font-size: clamp(2.4rem, 4.6vw, 3.85rem); font-weight: 800; line-height: 1.06;
        letter-spacing: -0.04em; color: var(--ink); margin: 0 0 0.9rem 0;
    }
    .licite-hero-title span { color: var(--green); }
    .licite-hero-sub {
        font-size: 0.94rem; line-height: 1.65; color: var(--muted);
        max-width: 500px; margin-bottom: 1.25rem;
    }
    .licite-base-card {
        background: rgba(255,255,255,.92); border: 1px solid rgba(187,207,184,.95);
        border-radius: 18px; padding: 20px 18px 16px;
        box-shadow: 12px 14px 0 rgba(210,226,202,.56), 0 14px 34px rgba(37,71,44,.09);
        transform: rotate(.75deg); margin: 0.25rem 0 1rem 0;
    }
    .licite-base-top {
        display: flex; align-items: center; justify-content: space-between; margin-bottom: 12px;
    }
    .licite-base-kicker {
        font-size: 12px; font-weight: 800; letter-spacing: 1px;
        color: #65756a; text-transform: uppercase;
    }
    .licite-base-badge {
        background: #edf4ea; color: var(--green); font-family: "Manrope", sans-serif;
        font-weight: 800; font-size: 15px; width: 28px; height: 28px;
        display: grid; place-items: center; border-radius: 9px;
    }
    .licite-base-title {
        font-family: "Manrope", sans-serif; font-size: 13px; font-weight: 800;
        color: #33473a; margin-bottom: 10px;
    }
    .licite-base-item {
        display: flex; align-items: center; gap: 9px; padding: 9px 0;
        border-top: 1px solid #d7e2d3; font-size: 12.5px; font-weight: 600; color: #526357;
    }
    .licite-base-dot {
        width: 7px; height: 7px; border-radius: 50%; flex-shrink: 0;
        background: #82a77e; box-shadow: 0 0 0 4px #eef4ec;
    }

    /* Perguntas lado a lado (2x2) estilo .suggestion do HTML */
    .licite-start-label {
        font-size: 0.84rem; color: var(--muted); margin: 0.6rem 0 0.5rem 0;
    }
    .st-key-licite_sugestoes {
        margin-bottom: 1.8rem;
    }
    .st-key-licite_sugestoes div[data-testid="stButton"] > button {
        width: 100%; justify-content: flex-start;
        background: rgba(255,255,255,.92); border: 1px solid #d7e1d5;
        border-radius: 10px; padding: 0.65rem 0.9rem; color: #435448;
        font-size: 0.84rem; font-weight: 600; text-align: left;
        box-shadow: 0 3px 8px rgba(34,60,41,.04);
    }
    .st-key-licite_sugestoes div[data-testid="stButton"] > button div,
    .st-key-licite_sugestoes div[data-testid="stButton"] > button p {
        width: 100%; text-align: left;
    }
    .st-key-licite_sugestoes div[data-testid="stButton"] > button:hover {
        border-color: #93ad93; color: var(--green);
        box-shadow: 0 7px 16px rgba(34,83,52,.09);
    }
    </style>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.markdown(
        """
        <div style="padding: 0.25rem 0 0.85rem 0; text-align: center;">
            <div style="display: flex; align-items: center; justify-content: center; gap: 12px;">
                <svg width="42" height="42" viewBox="-10 0 72 64" fill="none" aria-hidden="true" style="flex-shrink: 0;">
                    <g transform="rotate(45 30 22)">
                        <rect x="27" y="30" width="6" height="27" rx="3" fill="#B84B1E"/>
                        <rect x="26" y="30" width="8" height="4" rx="1" fill="#8C3210"/>
                        <rect x="19" y="14" width="22" height="16" rx="2" fill="#E87A3E"/>
                        <rect x="19" y="14" width="22" height="5" rx="1" fill="#F6A65A"/>
                        <rect x="14" y="12" width="6" height="20" rx="3" fill="#B84B1E"/>
                        <rect x="40" y="12" width="6" height="20" rx="3" fill="#B84B1E"/>
                    </g>
                    <rect x="35" y="48" width="20" height="3.5" rx="1.5" fill="#E87A3E"/>
                    <rect x="32" y="51" width="26" height="6" rx="3" fill="#B84B1E"/>
                </svg>
                <span style="font-family: Georgia, 'Times New Roman', serif; font-size: 1.7rem; font-weight: 800; letter-spacing: -0.03em; line-height: 1; color: #f3f7ef;">
                    licitemais<span style="color: #d8ed9c;">.</span>
                </span>
            </div>
            <div style="margin-top: 10px; font-size: 0.7rem; font-weight: 600; letter-spacing: 0.14em; text-transform: uppercase; color: #c1d1c1; text-align: center;">
                SEU ASSISTENTE DE LICITAÇÕES
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div style="display: flex; align-items: center; gap: 8px; margin: 1.6rem 0 0.75rem 0; color: #c1d1c1; font-size: 0.74rem; font-weight: 700; letter-spacing: 0.08em; text-transform: uppercase;">
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                <path d="M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z"/>
                <path d="M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z"/>
            </svg>
            <span>Base de conhecimento</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.expander("Legislação de licitações", expanded=False):
        st.markdown(
            "<div style='font-size:0.82rem; line-height:1.65; color:#dce6da;'>"
            "Lei nº 14.133/2021<br>"
            "Lei Complementar nº 123/2006<br>"
            "Lei nº 13.303/2016<br>"
            "Lei nº 12.846/2013<br>"
            "Lei nº 12.232/2010"
            "</div>",
            unsafe_allow_html=True,
        )

    with st.expander("Normas e regulamentos", expanded=False):
        st.markdown(
            "<div style='font-size:0.82rem; line-height:1.65; color:#dce6da;'>"
            "Decreto nº 10.818/2021<br>"
            "Decreto nº 10.947/2022<br>"
            "Decreto nº 11.246/2022<br>"
            "Decreto nº 11.430/2023<br>"
            "Decreto nº 11.461/2023<br>"
            "Decreto nº 11.462/2023<br>"
            "IN SEGES/ME nº 65/2021<br>"
            "IN SEGES/ME nº 67/2021<br>"
            "IN SEGES nº 58/2022<br>"
            "IN SEGES/ME nº 73/2022<br>"
            "IN SEGES/ME nº 81/2022<br>"
            "IN SEGES/MGI nº 2/2023<br>"
            "Portaria SEGES/ME nº 8.678/2021<br>"
            "Portaria SEGES/MGI nº 1.769/2023"
            "</div>",
            unsafe_allow_html=True,
        )

    with st.expander("Pareceres e orientações", expanded=False):
        st.markdown(
            "<div style='font-size:0.82rem; line-height:1.65; color:#dce6da;'>"
            "Perguntas e Respostas do PNCP"
            "</div>",
            unsafe_allow_html=True,
        )

if "mensagens" not in st.session_state:
    st.session_state.mensagens = []
if "docs" not in st.session_state:
    st.session_state.docs = {}

MAX_CHARS_POR_ARQUIVO = 4000
MAX_CHARS_TOTAL = 8000
PERGUNTA_PADRAO_ANEXO = (
    "Analise o documento anexado: em que etapa do processo de licitação estou "
    "e quais dúvidas posso ter a partir dele?"
)


_SUP = str.maketrans("0123456789", "⁰¹²³⁴⁵⁶⁷⁸⁹")


def _citacoes_para_superscrito(texto: str) -> str:
    """Converte citações [1], [2], [3] ou [1, 2] em ¹,²,³."""
    def grupo(m):
        return ",".join(n.translate(_SUP) for n in re.findall(r"\d+", m.group(0)))
    bloco = r"\[\d+(?:\s*,\s*\d+)*\]"
    return re.sub(rf"{bloco}(?:\s*,?\s*{bloco})*", grupo, texto)


def _renderizar_fontes(fontes: list[dict]):
    """Mostra a lista de fontes numeradas + link clicável (quando houver),
    sem expor o nome do arquivo .md.
    """
    if not fontes:
        st.caption("Nenhuma fonte específica retornada para esta resposta.")
        return
    for i, f in enumerate(fontes, start=1):
        n = f.get("numero", i)
        ref = f.get("referencia") or f["nome"]
        rotulo = "🌐 " if f.get("fonte_tipo") == "web" else ""
        if f.get("url"):
            st.markdown(f"**{n}.** {rotulo}[{ref}]({f['url']})")
        else:
            st.markdown(f"**{n}.** {rotulo}{ref}")


def _extrair_texto_bytes(nome: str, dados: bytes) -> str:
    """Extrai texto de PDF ou DOCX em memória. Retorna '' se não houver texto."""
    ext = Path(nome).suffix.lower()
    if ext == ".pdf":
        from pypdf import PdfReader
        leitor = PdfReader(io.BytesIO(dados))
        return "\n".join((p.extract_text() or "") for p in leitor.pages).strip()
    if ext == ".docx":
        from docx import Document
        d = Document(io.BytesIO(dados))
        partes = [p.text for p in d.paragraphs if p.text.strip()]
        for t in d.tables:
            for linha in t.rows:
                partes.append(" | ".join(c.text.strip() for c in linha.cells))
        return "\n".join(partes).strip()
    return ""


def _contexto_anexos(docs: dict) -> str:
    if not docs:
        return ""
    blocos, total = [], 0
    for nome, texto in docs.items():
        trecho = texto[:MAX_CHARS_POR_ARQUIVO][: max(0, MAX_CHARS_TOTAL - total)]
        if not trecho:
            break
        total += len(trecho)
        blocos.append(f"--- {nome} ---\n{trecho}")
    return (
        "\n\n[Contexto extraído de documento(s) anexado(s) pelo usuário. Use-o apenas "
        "para entender em que etapa ele está e quais são suas dúvidas; a resposta deve "
        "se basear nos trechos da base legal.]\n" + "\n\n".join(blocos)
    )


def _stream_texto(texto: str):
    """Gera palavras aos poucos para efeito de digitação no st.write_stream."""
    for parte in re.findall(r"\S+\s*", texto):
        yield parte
        time.sleep(0.02)


PERGUNTAS_INICIAIS = [
    "Quais documentos preciso para participar de uma licitação?",
    "Qual a diferença entre pregão e concorrência?",
    "Como funciona o recurso em uma licitação?",
    "Como posso impugnar um edital?",
]

welcome_slot = st.empty()
conversa_iniciada = any(m["role"] == "user" for m in st.session_state.mensagens)
if not conversa_iniciada:
    with welcome_slot.container():
        with st.container(key="licite_welcome"):
            col_esq, col_dir = st.columns([1.45, 1], gap="large")
            with col_esq:
                st.markdown(
                    '<div class="licite-hero-title">Dúvidas sobre<br><span>licitações públicas?</span></div>'
                    '<div class="licite-hero-sub">'
                    "Pergunte sobre leis, prazos, editais e procedimentos. "
                    "Anexe um documento para contextualizar sua pergunta quando precisar."
                    "</div>",
                    unsafe_allow_html=True,
                )
            with col_dir:
                st.markdown(
                    """
                    <div class="licite-base-card">
                        <div class="licite-base-top">
                            <span class="licite-base-kicker">NA BASE</span>
                            <span class="licite-base-badge">§</span>
                        </div>
                        <div class="licite-base-title">Licitações públicas</div>
                        <div class="licite-base-item"><span class="licite-base-dot"></span>Legislação de licitações</div>
                        <div class="licite-base-item"><span class="licite-base-dot"></span>Normas e regulamentos</div>
                        <div class="licite-base-item"><span class="licite-base-dot"></span>Pareceres e orientações</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

            st.markdown('<div class="licite-start-label">Se precisar de um ponto de partida</div>', unsafe_allow_html=True)
            with st.container(key="licite_sugestoes"):
                for linha in (PERGUNTAS_INICIAIS[:2], PERGUNTAS_INICIAIS[2:]):
                    c1, c2 = st.columns(2, gap="small")
                    for col, q in zip((c1, c2), linha):
                        with col:
                            if st.button(q, key=f"sugestao_{PERGUNTAS_INICIAIS.index(q)}", use_container_width=True):
                                st.session_state.pergunta_sugerida = q
                                st.rerun()

for msg in st.session_state.mensagens:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg.get("fontes"):
            with st.expander("Fontes consultadas"):
                _renderizar_fontes(msg["fontes"])

pergunta_clicada = st.session_state.pop("pergunta_sugerida", None)
entrada = st.chat_input(
    "Pergunte sobre leis, prazos, editais ou anexe um PDF/DOCX...",
    accept_file="multiple",
    file_type=["pdf", "docx"],
)

if pergunta_clicada or entrada:
    if pergunta_clicada:
        texto_usuario = pergunta_clicada
        arquivos = []
    else:
        texto_usuario = (entrada.text or "").strip() if hasattr(entrada, "text") else str(entrada).strip()
        arquivos = list(entrada.files or []) if hasattr(entrada, "files") else []

    if texto_usuario or arquivos:
        welcome_slot.empty()
        avisos, nomes = [], []
        for arq in arquivos:
            nomes.append(arq.name)
            try:
                texto_doc = _extrair_texto_bytes(arq.name, arq.getvalue())
            except Exception as e:
                texto_doc = ""
                avisos.append(f"Não consegui ler **{arq.name}** ({type(e).__name__}).")
            if texto_doc:
                st.session_state.docs[arq.name] = texto_doc
            elif not any(arq.name in av for av in avisos):
                avisos.append(f"**{arq.name}** não tem texto extraível (talvez seja um PDF escaneado).")

        exibicao = texto_usuario or PERGUNTA_PADRAO_ANEXO
        if nomes:
            exibicao += "\n\n" + "\n".join(f"📎 {n}" for n in nomes)

        historico_textual = "\n".join(
            f"{m['role']}: {m['content']}" for m in st.session_state.mensagens[-6:]
        )
        st.session_state.mensagens.append({"role": "user", "content": exibicao})
        with st.chat_message("user"):
            st.markdown(exibicao)

        pergunta_enriquecida = (texto_usuario or PERGUNTA_PADRAO_ANEXO) + _contexto_anexos(st.session_state.docs)

        with st.chat_message("assistant"):
            try:
                with st.spinner("Consultando a base documental..."):
                    resultado = responder(pergunta_enriquecida, historico=historico_textual)
            except Exception as e:
                st.error(f"Não foi possível concluir a consulta agora ({type(e).__name__}). Tente novamente.")
                st.stop()

            resposta_formatada = _citacoes_para_superscrito(resultado["resposta"])
            st.write_stream(_stream_texto(resposta_formatada))
            if avisos:
                st.warning(" ".join(avisos))
            if resultado.get("fontes"):
                with st.expander("Fontes consultadas"):
                    _renderizar_fontes(resultado["fontes"])

        st.session_state.mensagens.append({
            "role": "assistant",
            "content": resposta_formatada,
            "fontes": resultado.get("fontes", []),
        })
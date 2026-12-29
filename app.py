import streamlit as st
import backend as db
from views.admin_view import render_admin_dashboard
from views.teacher_view import render_teacher_dashboard
from views.student_view import render_student_dashboard
from views.theme import apply_banco_mais_theme, get_page_icon, render_brand_header

# Configuração da página do Streamlit
st.set_page_config(
    page_title="Banco Mais",
    page_icon=get_page_icon(),
    layout="wide",
)
apply_banco_mais_theme()

# Inicialização da base (executada apenas uma vez por processo)
@st.cache_resource
def _initialize_database():
    db.init_db()
    return True

_initialize_database()

# ==========================================
# GERENCIAMENTO DE SESSÃO (Streamlit)
# ==========================================
if "user" not in st.session_state:
    st.session_state["user"] = None
if "user_type" not in st.session_state:
    st.session_state["user_type"] = 1
if "school_id" not in st.session_state:
    st.session_state["school_id"] = None
if "class_id" not in st.session_state:
    st.session_state["class_id"] = None
if "session_token" not in st.session_state:
    st.session_state["session_token"] = None

# Restaura sessão automaticamente caso o usuário atualize (F5) a página
if st.session_state["user"] is None:
    url_token = st.query_params.get("token")
    if url_token:
        restored_user = db.validate_session_token(url_token)
        if restored_user:
            st.session_state["user"] = restored_user["username"]
            st.session_state["user_type"] = restored_user["user_type"]
            st.session_state["school_id"] = restored_user["school_id"]
            st.session_state["class_id"] = restored_user["class_id"]
            st.session_state["session_token"] = url_token
        else:
            st.query_params.clear()


def logout():
    token = st.session_state.get("session_token") or st.query_params.get("token")
    if token:
        db.delete_session_token(token)
    st.query_params.clear()
    st.session_state["user"] = None
    st.session_state["user_type"] = 1
    st.session_state["school_id"] = None
    st.session_state["class_id"] = None
    st.session_state["session_token"] = None
    st.session_state.pop("admin_nav_section", None)
    st.rerun()


# ==========================================
# ROTEAMENTO DE TELAS
# ==========================================
if st.session_state["user"] is None:
    col_left, col_center, col_right = st.columns([1, 1.35, 1])
    with col_center:
        render_brand_header(
            title="Banco Mais",
            subtitle="Projeto de Práticas e Lições de Educação Financeira Escolar",
            tag="Acesso Seguro • Ambiente Escolar",
        )

        with st.form("login_form"):
            user_input = st.text_input("Usuário", placeholder="Digite seu login escolar")
            pass_input = st.text_input("Senha", type="password", placeholder="Digite sua senha")
            submit = st.form_submit_button("Entrar no Banco Mais", type="primary", use_container_width=True)

            if submit:
                success, res = db.login_user(user_input, pass_input)
                if success:
                    token = db.create_session_token(res["username"])
                    st.session_state["user"] = res["username"]
                    st.session_state["user_type"] = res["user_type"]
                    st.session_state["school_id"] = res["school_id"]
                    st.session_state["class_id"] = res["class_id"]
                    st.session_state["session_token"] = token
                    st.query_params["token"] = token
                    st.rerun()
                else:
                    st.error(f"❌ {res}")

        st.caption("📘 Caderno digital de moedas B+ para alunos, professores e coordenação.")

elif st.session_state["user_type"] == 2:
    render_admin_dashboard(logout)

elif st.session_state["user_type"] == 3:
    if not db.is_user_active(st.session_state["user"]):
        logout()
    render_teacher_dashboard(logout)

else:
    if not db.is_user_active(st.session_state["user"]):
        logout()
    render_student_dashboard(logout)

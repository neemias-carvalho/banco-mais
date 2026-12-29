from datetime import datetime
import pandas as pd
import streamlit as st
import backend as db
from views.theme import render_brand_header


def render_student_dashboard(logout_callback):
    current_user = st.session_state["user"]
    student_school_id = st.session_state["school_id"]
    student_class_id = st.session_state["class_id"]

    school_name, class_name = db.get_school_and_class_names(student_school_id, student_class_id)
    full_name = db.get_user_full_name(current_user)
    balance = float(db.get_balance(current_user))
    pending_out = db.get_pending_outgoing_amount(current_user)

    st.sidebar.title("🎒 Caderno do Aluno")
    if full_name:
        st.sidebar.write(f"Nome: **{full_name}**")
    st.sidebar.write(f"Login: **{current_user}**")
    st.sidebar.write(f"Escola: **{school_name}**")
    st.sidebar.write(f"Série/Turma: **{class_name}**")
    if st.sidebar.button("Sair", type="secondary", use_container_width=True):
        logout_callback()

    render_brand_header("Banco Mais", f"Carteira Escolar de {full_name or current_user}", "Painel do Aluno • B+")
    st.metric(label="Seu Saldo Atual", value=f"{balance:.2f} B+")
    if pending_out > 0:
        st.caption(f"⏳ Você possui **{pending_out:.2f} B+** em solicitações aguardando aprovação do administrador.")

    tab_transfer, tab_withdraw, tab_history, tab_charts, tab_settings = st.tabs([
        "💸 Transferir",
        "💵 Sacar",
        "📜 Extrato",
        "📊 Gráficos",
        "🔑 Alterar Senha"
    ])

    with tab_transfer:
        st.subheader("Transferência de B+")
        st.caption("ℹ️ Você pode solicitar transferência de B+ para alunos de qualquer escola e turma. A operação será efetivada após aprovação do administrador.")
        grouped_students = db.get_students_grouped_by_school(exclude_username=current_user)
        if not grouped_students:
            st.info("Não há outros alunos cadastrados para receber transferências.")
        else:
            school_options = list(grouped_students.keys())
            default_school_idx = school_options.index(school_name) if school_name in school_options else 0
            selected_dest_school = st.selectbox(
                "1. Selecione a Escola do Destinatário",
                school_options,
                index=default_school_idx,
                key="student_transf_school"
            )
            school_students = grouped_students[selected_dest_school]
            student_labels = [
                f"{item['username']} ({item['class_name']})" for item in school_students
            ]
            label_to_username = {
                f"{item['username']} ({item['class_name']})": item["username"]
                for item in school_students
            }
            selected_label = st.selectbox(
                f"2. Selecione o Destinatário ({selected_dest_school})",
                student_labels,
                key="student_transf_recipient"
            )
            destinatario = label_to_username[selected_label]
            valor_transf = st.number_input("Valor (B+)", min_value=1.0, value=10.0, step=5.0)

            if st.button("Solicitar Envio", type="primary"):
                success, msg = db.request_transfer(
                    current_user,
                    "Aluno",
                    current_user,
                    destinatario,
                    valor_transf,
                    description="Transferência solicitada pelo aluno"
                )
                if success:
                    st.success(f"✅ {msg}")
                else:
                    st.error(f"❌ {msg}")

    with tab_withdraw:
        st.subheader("Sacar B+")
        st.caption("ℹ️ O saque será efetivado após aprovação do administrador.")
        max_avail = max(1.0, balance - pending_out)
        valor_saque = st.number_input("Valor do Saque (B+)", min_value=1.0, max_value=max_avail, value=min(10.0, max_avail), step=5.0)

        if st.button("Solicitar Saque", type="primary"):
            success, msg = db.request_withdraw(current_user, "Aluno", current_user, valor_saque, description="Saque solicitado pelo aluno")
            if success:
                st.success(f"✅ {msg}")
            else:
                st.error(f"❌ {msg}")

    with tab_history:
        st.subheader("Extrato de Transações Efetivadas")
        history = db.get_history(current_user)
        if not history:
            st.info("Nenhuma movimentação efetivada ainda.")
        else:
            records = []
            for row in history:
                sender = row["sender"]
                receiver = row["receiver"]
                amt = float(row["amount"])
                timestamp = row["timestamp"]
                desc = row["description"]

                if sender == current_user:
                    tipo = "ENVIO ⬆️"
                    outro = f"Para: {receiver}"
                    val_str = f"-{amt:.2f} B+"
                else:
                    tipo = "RECEBIMENTO ⬇️"
                    outro = f"De: {sender}"
                    val_str = f"+{amt:.2f} B+"

                records.append({
                    "Tipo": tipo,
                    "Origem/Destino": outro,
                    "Descrição": desc,
                    "Valor": val_str,
                    "Data/Hora": str(timestamp)
                })

            df_hist = pd.DataFrame(records)
            st.dataframe(df_hist, use_container_width=True, hide_index=True)

        st.divider()
        st.subheader("Status de Solicitações (Depósitos, Saques e Transferências)")
        student_reqs = db.get_user_operation_requests(current_user)
        if not student_reqs:
            st.info("Nenhuma solicitação registrada.")
        else:
            req_records = []
            for rq in student_reqs:
                st_label = "⏳ PENDENTE" if rq["status"] == "PENDENTE" else ("✅ APROVADA" if rq["status"] == "APROVADA" else "❌ REPROVADA")
                if rq["op_type"] == "DEPOSITO":
                    tipo_label = "Depósito"
                    origem_label = "ADMIN / DEPÓSITO"
                    destino_label = rq["receiver_username"]
                elif rq["op_type"] == "SAQUE":
                    tipo_label = "Saque"
                    origem_label = rq["sender_username"]
                    destino_label = "CAIXA / SAQUE"
                else:
                    tipo_label = "Transferência"
                    origem_label = rq["sender_username"]
                    destino_label = rq["receiver_username"]

                req_records.append({
                    "ID": rq["id"],
                    "Tipo": tipo_label,
                    "Origem": origem_label,
                    "Destino": destino_label,
                    "Valor (B+)": f"{float(rq['amount']):.2f}",
                    "Motivo / Descrição": rq["description"] or "-",
                    "Status": st_label,
                    "Obs. Admin": rq["review_note"] or "-",
                    "Data": str(rq["created_at"])
                })
            st.dataframe(pd.DataFrame(req_records), use_container_width=True, hide_index=True)

    with tab_charts:
        st.subheader("Gráficos do Aluno")
        today = datetime.now()
        current_year = today.year
        current_month = today.month
        selected_year = st.selectbox(
            "Ano de referência",
            options=[current_year, current_year - 1, current_year - 2],
            index=0,
            key="student_chart_year"
        )

        st.markdown("#### 1. Extrato do Ano (Linha)")
        history_all = db.get_history(current_user)
        month_labels = [
            "Jan", "Fev", "Mar", "Abr", "Mai", "Jun",
            "Jul", "Ago", "Set", "Out", "Nov", "Dez"
        ]
        monthly_debit = {m: 0.0 for m in range(1, 13)}
        monthly_credit = {m: 0.0 for m in range(1, 13)}
        has_year_tx = False

        for row in history_all:
            ts = row.get("timestamp")
            if ts is None:
                continue
            dt = pd.to_datetime(ts, errors="coerce")
            if pd.isna(dt) or int(dt.year) != int(selected_year):
                continue
            has_year_tx = True
            amt = float(row.get("amount") or 0.0)
            month_idx = int(dt.month)
            if row.get("sender") == current_user:
                monthly_debit[month_idx] += amt
            if row.get("receiver") == current_user:
                monthly_credit[month_idx] += amt

        monthly_net = {m: monthly_credit[m] - monthly_debit[m] for m in range(1, 13)}
        monthly_balance = {}

        if int(selected_year) == int(current_year):
            running = balance
            for m in range(current_month, 0, -1):
                monthly_balance[m] = round(running, 2)
                running -= monthly_net[m]
            last_known = monthly_balance[current_month]
            for m in range(current_month + 1, 13):
                monthly_balance[m] = last_known
        else:
            running = 0.0
            for m in range(1, 13):
                running += monthly_net[m]
                monthly_balance[m] = round(running, 2)

        extract_rows = [
            {
                "Mês": month_labels[m - 1],
                "Debitado (B+)": round(monthly_debit[m], 2),
                "Creditado (B+)": round(monthly_credit[m], 2),
                "Saldo Atual (B+)": monthly_balance[m],
            }
            for m in range(1, 13)
        ]

        df_extract = pd.DataFrame(extract_rows)
        df_extract["Mês"] = pd.Categorical(df_extract["Mês"], categories=month_labels, ordered=True)
        df_extract = df_extract.sort_values("Mês").set_index("Mês")
        st.line_chart(df_extract, use_container_width=True)
        if not has_year_tx:
            st.caption(f"ℹ️ Sem movimentações registradas em {selected_year}; exibindo linhas zeradas para o ano.")

        st.divider()
        st.markdown("#### 2. Comparativo de Saldos (Linha)")
        benchmarks = db.get_student_balance_benchmarks(
            current_user,
            school_id=student_school_id,
            class_id=student_class_id
        )
        df_bench = pd.DataFrame(
            {
                "Saldo (B+)": [
                    round(benchmarks["system_max"], 2),
                    round(benchmarks["school_max"], 2),
                    round(benchmarks["class_max"], 2),
                    round(benchmarks["user_balance"], 2),
                ]
            },
            index=[
                "Maior do Sistema",
                "Maior da Escola",
                "Maior da Sala",
                "Seu Saldo",
            ]
        )
        st.line_chart(df_bench, use_container_width=True)

    with tab_settings:
        st.subheader("Alterar Senha")
        pass_feedback = st.session_state.pop("student_pass_feedback", None)
        if pass_feedback:
            level, text = pass_feedback
            if level == "success":
                st.success(text)
            else:
                st.error(text)

        with st.form("form_student_change_pass", clear_on_submit=True):
            old_p = st.text_input("Senha Atual", type="password")
            new_p = st.text_input("Nova Senha", type="password")
            submitted_pass = st.form_submit_button("Salvar Nova Senha", type="primary")

        if submitted_pass:
            success, msg = db.change_password(current_user, old_p, new_p)
            if success:
                st.session_state["student_pass_feedback"] = ("success", f"✅ {msg}")
                st.rerun()
            else:
                st.error(f"❌ {msg}")

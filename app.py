import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import date, timedelta
from database.db import create_tables
from modules.auth import register_user, login_user
from modules.session import initialize_session, start_session, logout_user
from modules.transactions import add_transaction, get_transactions, delete_transaction
from modules.budgets import set_budget, get_budgets, delete_budget, get_budget_summary
from modules.goals import (
    create_goals_table,
    create_goal,
    get_goal_progress,
    update_saved_amount,
    delete_goal,
)
from modules.analytics import (
    get_financial_summary,
    get_category_expenses,
    get_monthly_expenses,
    get_monthly_financial_analysis,
    get_highest_spending_category,
    get_financial_health_insights,
    get_average_monthly_expenses,
)
from modules.risk_engine import calculate_financial_health
from modules.anomaly_detector import detect_spending_anomalies
from modules.cashflow import predict_monthly_expenses
from modules.recommendations import generate_recommendations
from modules.reports import create_csv_report, create_pdf_report

st.set_page_config(
    page_title='SpendShield | Financial Intelligence',
    page_icon='🛡️',
    layout='wide',
    initial_sidebar_state='expanded'
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

* {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: radial-gradient(circle at 15% 10%, #0e1a36 0%, #060b16 55%, #050912 100%);
    color: #f1f5f9;
}

[data-testid="stHeader"] {
    background: transparent;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #091329 0%, #070e1f 100%);
    border-right: 1px solid #192847;
    min-width: 265px;
}

[data-testid="stSidebar"] > div {
    padding-left: 16px;
    padding-right: 16px;
}

[data-testid="stSidebar"] * {
    color: #dbe6f8;
}

.block-container {
    max-width: 1520px;
    padding-top: 1.5rem;
    padding-bottom: 2.5rem;
    padding-left: 2rem;
    padding-right: 2rem;
}

h1, h2, h3 {
    color: #f8fafc !important;
}

p, label {
    color: #9fb0ca;
}

.brand-row {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 6px 4px 14px 4px;
}

.brand-logo {
    width: 36px;
    height: 36px;
    border-radius: 10px;
    background: linear-gradient(135deg, #2563eb, #38bdf8);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 19px;
    box-shadow: 0 6px 18px rgba(37, 99, 235, 0.35);
}

.brand {
    font-size: 22px;
    font-weight: 800;
    color: #ffffff;
    letter-spacing: -0.3px;
}

.eyebrow {
    color: #60a5fa;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 1.8px;
    text-transform: uppercase;
}

.hero-title {
    font-size: 30px;
    font-weight: 800;
    color: #ffffff;
    margin-top: 4px;
    letter-spacing: -0.5px;
}

.subtitle {
    color: #8fa3c2;
    font-size: 14px;
    margin-top: 2px;
}

.section-title {
    font-size: 18px;
    font-weight: 700;
    color: #f8fafc;
    margin-top: 20px;
    margin-bottom: 12px;
}

/* DASHBOARD KPI CARDS */

.kpi-card {
    border-radius: 16px;
    padding: 18px 20px;
    border: 1px solid rgba(255, 255, 255, 0.08);
    min-height: 118px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    box-shadow: 0 12px 28px rgba(0, 0, 0, 0.28);
}

.kpi-income {
    background: linear-gradient(135deg, rgba(16, 185, 129, 0.22) 0%, rgba(13, 35, 46, 0.92) 65%, rgba(11, 22, 42, 0.96) 100%);
    border-color: rgba(16, 185, 129, 0.28);
}

.kpi-expense {
    background: linear-gradient(135deg, rgba(244, 63, 94, 0.22) 0%, rgba(45, 17, 36, 0.92) 65%, rgba(11, 22, 42, 0.96) 100%);
    border-color: rgba(244, 63, 94, 0.28);
}

.kpi-savings {
    background: linear-gradient(135deg, rgba(99, 102, 241, 0.24) 0%, rgba(25, 24, 58, 0.92) 65%, rgba(11, 22, 42, 0.96) 100%);
    border-color: rgba(99, 102, 241, 0.30);
}

.kpi-top {
    display: flex;
    align-items: center;
    gap: 10px;
    font-size: 13px;
    font-weight: 600;
    color: #dbeafe;
}

.kpi-badge {
    width: 30px;
    height: 30px;
    border-radius: 9px;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font-size: 15px;
    background: rgba(255, 255, 255, 0.08);
}

.kpi-value {
    font-size: clamp(1.35rem, 2vw, 1.85rem);
    font-weight: 800;
    color: #ffffff;
    margin-top: 8px;
    letter-spacing: -0.5px;
}

.kpi-sub {
    font-size: 12px;
    color: #9fb2ce;
    margin-top: 4px;
}

/* DASHBOARD CARDS */

.dash-card {
    background: linear-gradient(180deg, rgba(16, 27, 50, 0.92) 0%, rgba(10, 18, 35, 0.96) 100%);
    border: 1px solid #1d2e4e;
    border-radius: 16px;
    padding: 18px 20px;
    margin-bottom: 14px;
}

.card-header-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 12px;
}

.card-title-text {
    font-size: 16px;
    font-weight: 700;
    color: #f8fafc;
}

.card-link-muted {
    font-size: 12px;
    color: #60a5fa;
    font-weight: 600;
}

.trophy-card {
    background: linear-gradient(145deg, #1d4ed8 0%, #2563eb 48%, #1e1b4b 100%);
    border: 1px solid rgba(147, 197, 253, 0.25);
    border-radius: 16px;
    padding: 20px 18px;
    text-align: center;
    min-height: 265px;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
}

.tx-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 9px 0;
    border-bottom: 1px solid rgba(148, 163, 184, 0.12);
}

.tx-row:last-child {
    border-bottom: none;
}

.tx-left {
    display: flex;
    align-items: center;
    gap: 11px;
}

.tx-icon {
    width: 34px;
    height: 34px;
    border-radius: 10px;
    background: rgba(59, 130, 246, 0.14);
    border: 1px solid rgba(96, 165, 250, 0.22);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 15px;
}

.tx-name {
    font-size: 13.5px;
    font-weight: 700;
    color: #f1f5f9;
}

.tx-meta {
    font-size: 11.5px;
    color: #889bb8;
}

.tx-amt-neg {
    font-size: 13.5px;
    font-weight: 700;
    color: #fb7185;
}

.tx-amt-pos {
    font-size: 13.5px;
    font-weight: 700;
    color: #34d399;
}

/* STANDARD METRICS */

[data-testid="stMetric"] {
    background: linear-gradient(145deg, #13213c, #0c1528);
    border: 1px solid #1f3256;
    border-radius: 14px;
    padding: 16px 18px;
}

[data-testid="stMetricLabel"] {
    color: #9fb2ce !important;
    font-size: 0.82rem !important;
}

[data-testid="stMetricValue"] {
    color: #ffffff !important;
    font-weight: 800;
}

/* INPUTS & BUTTONS */

.stTextInput input,
.stNumberInput input,
.stDateInput input,
.stTextArea textarea {
    background: #0d182e !important;
    color: #f8fafc !important;
    border: 1px solid #24395e !important;
    border-radius: 10px !important;
}

[data-baseweb="select"] > div {
    background: #0d182e;
    color: #f8fafc;
    border-radius: 10px;
}

.stButton button,
.stFormSubmitButton button,
[data-testid="stFormSubmitButton"] button,
[data-testid="stBaseButton-secondaryFormSubmit"],
[data-testid="baseButton-secondaryFormSubmit"] {
    background: linear-gradient(95deg, #2563eb, #4f46e5) !important;
    color: #ffffff !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 700 !important;
    min-height: 40px !important;
}

.stButton button:hover,
.stFormSubmitButton button:hover,
[data-testid="stFormSubmitButton"] button:hover,
[data-testid="stBaseButton-secondaryFormSubmit"]:hover,
[data-testid="baseButton-secondaryFormSubmit"]:hover {
    filter: brightness(1.12);
}

[data-testid="stDataFrame"] {
    border: 1px solid #1e3154;
    border-radius: 12px;
}

[data-testid="stProgressBar"] > div > div {
    background: linear-gradient(90deg, #3b82f6, #10b981);
}

hr {
    border-color: #192847;
}

#MainMenu, footer {
    visibility: hidden;
}

[data-testid="stSidebar"] [data-testid="stRadio"] label {
    font-size: 14px;
    font-weight: 500;
    padding-top: 4px;
    padding-bottom: 4px;
}
</style>
""", unsafe_allow_html=True)


def money(value):
    try:
        return f'₹{float(value):,.2f}'
    except (TypeError, ValueError):
        return '₹0.00'


def money_compact(value):
    try:
        num = float(value)
        if abs(num - round(num)) < 1e-9:
            return f'₹{int(round(num)):,}'
        return f'₹{num:,.2f}'
    except (TypeError, ValueError):
        return '₹0'


def page_header(title, subtitle):
    st.markdown('<div class="eyebrow">SPENDSHIELD / FINANCIAL INTELLIGENCE</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="hero-title">{title}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="subtitle">{subtitle}</div>', unsafe_allow_html=True)


def section_title(title):
    st.markdown(f'<div class="section-title">{title}</div>', unsafe_allow_html=True)


def chart_layout(height=280, margin=None):
    return {
        'template': 'plotly_dark',
        'paper_bgcolor': 'rgba(0,0,0,0)',
        'plot_bgcolor': 'rgba(0,0,0,0)',
        'font': {'color': '#cbd5e1', 'size': 12},
        'margin': margin if margin is not None else {'l': 38, 'r': 16, 't': 24, 'b': 34},
        'height': height,
        'hovermode': 'x unified'
    }


def show_spending_donut(categories, total_expenses_val):
    if categories is None or categories.empty:
        st.info('Add expense transactions to see your category breakdown.')
        return

    df = categories.copy()
    df['total'] = pd.to_numeric(df['total'], errors='coerce').fillna(0)
    df = df[df['total'] > 0].sort_values('total', ascending=False)

    if df.empty:
        st.info('No positive expense totals to display.')
        return

    palette = ['#3b82f6', '#f97316', '#10b981', '#8b5cf6', '#06b6d4', '#ec4899']
    total_val = float(df['total'].sum())

    left_donut, right_legend = st.columns([1.15, 1], gap='small')

    with left_donut:
        fig = go.Figure(data=[go.Pie(
            labels=df['category'],
            values=df['total'],
            hole=0.68,
            marker=dict(colors=palette[:len(df)], line=dict(color='#0b1326', width=2)),
            textinfo='none',
            hovertemplate='<b>%{label}</b><br>₹%{value:,.2f} (%{percent})<extra></extra>'
        )])
        fig.update_layout(
            **chart_layout(235, margin=dict(l=8, r=8, t=10, b=10)),
            showlegend=False,
            annotations=[dict(
                text=f"<b>{money_compact(total_expenses_val or total_val)}</b><br><span style='font-size:11px;color:#94a3b8;'>Total Expenses</span>",
                x=0.5, y=0.5, font_size=14, showarrow=False, font_color='#f8fafc'
            )]
        )
        st.plotly_chart(fig, use_container_width=True)

    with right_legend:
        st.markdown('<div style="padding-top:12px;">', unsafe_allow_html=True)
        for idx, (_, row) in enumerate(df.iterrows()):
            pct = (float(row['total']) / total_val * 100) if total_val > 0 else 0.0
            dot_color = palette[idx % len(palette)]
            st.markdown(
                f"<div style='display:flex;justify-content:space-between;align-items:center;padding:5px 2px;font-size:13px;'>"
                f"<span style='display:flex;align-items:center;gap:8px;color:#e2e8f0;'>"
                f"<span style='width:9px;height:9px;border-radius:50%;background:{dot_color};display:inline-block;'></span>"
                f"{row['category']}</span>"
                f"<span style='color:#cbd5e1;font-weight:600;'>{pct:.1f}%</span>"
                f"</div>",
                unsafe_allow_html=True
            )
        st.markdown('</div>', unsafe_allow_html=True)


def show_monthly_trend_chart(data, height=235):
    if data is None or data.empty:
        st.info('Add income and expense transactions to view the monthly trend.')
        return

    if not {'month', 'income', 'expenses'}.issubset(data.columns):
        st.warning('Monthly financial data is missing required columns.')
        return

    chart_data = data.copy()
    chart_data['income'] = pd.to_numeric(chart_data['income'], errors='coerce').fillna(0)
    chart_data['expenses'] = pd.to_numeric(chart_data['expenses'], errors='coerce').fillna(0)
    chart_data = chart_data.sort_values('month')

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=chart_data['month'],
        y=chart_data['income'],
        mode='lines+markers',
        name='Income',
        line=dict(color='#10b981', width=2.5),
        marker=dict(size=6, color='#10b981')
    ))
    fig.add_trace(go.Scatter(
        x=chart_data['month'],
        y=chart_data['expenses'],
        mode='lines+markers',
        name='Expenses',
        line=dict(color='#3b82f6', width=2.5),
        marker=dict(size=6, color='#3b82f6')
    ))

    fig.update_layout(
        **chart_layout(height),
        legend=dict(orientation='h', y=1.15, x=1.0, xanchor='right', font=dict(size=12))
    )
    fig.update_xaxes(showgrid=False, tickfont=dict(color='#94a3b8'))
    fig.update_yaxes(
        showgrid=True,
        gridcolor='rgba(148, 163, 184, 0.12)',
        tickfont=dict(color='#94a3b8'),
        rangemode='tozero'
    )
    st.plotly_chart(fig, use_container_width=True)


def show_category_chart(categories):
    if categories is None or categories.empty:
        st.info('No expense category data available.')
        return

    fig = px.pie(
        categories, names='category', values='total', hole=0.58,
        color_discrete_sequence=px.colors.qualitative.Set2
    )
    fig.update_traces(textposition='inside', textinfo='percent+label')
    fig.update_layout(**chart_layout(360), showlegend=True)
    st.plotly_chart(fig, use_container_width=True)


def category_icon(category_name):
    icons = {
        'Food': '🍽️',
        'Food & Dining': '🍽️',
        'Shopping': '🛍️',
        'Transport': '🚗',
        'Rent': '🏠',
        'Bills': '⚡',
        'Healthcare': '🩺',
        'Education': '🎓',
        'Entertainment': '🎬',
        'Investment': '📈',
        'Salary': '💼',
    }
    return icons.get(str(category_name), '💳')


def import_transactions_from_csv(uploaded_file, target_user_id):
    """Validate and insert transactions from a CSV upload."""
    try:
        raw_df = pd.read_csv(uploaded_file)
    except Exception as exc:
        return 0, [f"Could not read CSV file: {exc}"]

    if raw_df.empty:
        return 0, ["Uploaded CSV file contains no rows."]

    df = raw_df.copy()
    df.columns = [str(col).strip().lower() for col in df.columns]

    required_cols = {'type', 'amount', 'category', 'date'}
    missing = sorted(required_cols - set(df.columns))
    if missing:
        return 0, [f"Missing required column(s): {', '.join(missing)}"]

    imported_count = 0
    errors = []

    for idx, row in df.iterrows():
        row_num = idx + 2
        tx_type = str(row.get('type', '')).strip().lower()
        tx_cat = str(row.get('category', '')).strip()
        tx_desc = '' if pd.isna(row.get('description')) else str(row.get('description')).strip()

        if tx_type not in {'income', 'expense'}:
            errors.append(f"Row {row_num}: 'type' must be 'income' or 'expense'.")
            continue

        if not tx_cat:
            errors.append(f"Row {row_num}: 'category' cannot be empty.")
            continue

        try:
            tx_amt = float(row.get('amount'))
            if pd.isna(tx_amt) or tx_amt <= 0:
                errors.append(f"Row {row_num}: 'amount' must be greater than 0.")
                continue
        except (TypeError, ValueError):
            errors.append(f"Row {row_num}: invalid 'amount' value.")
            continue

        parsed_date = pd.to_datetime(row.get('date'), errors='coerce')
        if pd.isna(parsed_date):
            errors.append(f"Row {row_num}: invalid 'date' format.")
            continue

        ok, msg = add_transaction(
            target_user_id,
            tx_amt,
            tx_type,
            tx_cat,
            tx_desc,
            parsed_date.strftime('%Y-%m-%d')
        )
        if ok:
            imported_count += 1
        else:
            errors.append(f"Row {row_num}: {msg}")

    return imported_count, errors


create_tables()
create_goals_table()
initialize_session(st.session_state)


# --------------------------------------------------
# LOGIN AND REGISTRATION
# --------------------------------------------------

if not st.session_state['logged_in']:

    left, right = st.columns([1.2, 0.8], gap='large')

    with left:
        st.markdown('<br>', unsafe_allow_html=True)
        st.markdown(
            '<div class="brand-row"><div class="brand-logo">🛡️</div><div class="brand">SpendShield</div></div>',
            unsafe_allow_html=True
        )
        st.markdown('<div class="eyebrow">PERSONAL FINANCIAL INTELLIGENCE</div>', unsafe_allow_html=True)
        st.markdown(
            '<div style="font-size:38px; font-weight:800; color:white; margin-top:28px; line-height:1.25;">'
            'Take control of your money. <span style="color:#60a5fa;">Understand your financial future.</span></div>',
            unsafe_allow_html=True
        )
        st.markdown(
            '<p style="font-size:15.5px; line-height:1.85; color:#94a3b8; margin-top:16px;">'
            'Track transactions, monitor budgets and savings goals, detect unusual spending, '
            'and forecast future cash flow in one dashboard.</p>',
            unsafe_allow_html=True
        )
        st.write('🛡️ Secure multi-user account isolation')
        st.write('📊 Interactive spending & monthly trend analytics')
        st.write('🤖 Risk scoring & anomaly detection')
        st.write('📈 Cash-flow forecasting & PDF/CSV reports')

    with right:
        st.subheader('Welcome to SpendShield')
        st.caption('Login or create your account.')
        login_tab, register_tab = st.tabs(['Login', 'Register'])

        with login_tab:
            with st.form('login_form'):
                username = st.text_input('Username', key='login_username')
                password = st.text_input('Password', type='password', key='login_password')
                login_submit = st.form_submit_button('Login', use_container_width=True)

            if login_submit:
                success, result = login_user(username, password)
                if success:
                    start_session(st.session_state, result)
                    st.rerun()
                else:
                    st.error(result)

        with register_tab:
            with st.form('register_form'):
                new_username = st.text_input('Username', key='register_username')
                email = st.text_input('Email', key='register_email')
                new_password = st.text_input('Password', type='password', key='register_password')
                confirm_password = st.text_input('Confirm Password', type='password', key='confirm_password')
                register_submit = st.form_submit_button('Create Account', use_container_width=True)

            if register_submit:
                if not all([new_username, email, new_password, confirm_password]):
                    st.warning('Please fill all fields.')
                elif new_password != confirm_password:
                    st.error('Passwords do not match.')
                elif len(new_password) < 8:
                    st.error('Password must contain at least 8 characters.')
                else:
                    success, message = register_user(new_username, email, new_password)
                    if success:
                        st.success(message)
                    else:
                        st.error(message)


# --------------------------------------------------
# MAIN APPLICATION
# --------------------------------------------------

else:

    user = st.session_state['user']
    user_id = user['user_id']

    with st.sidebar:
        st.markdown(
            '<div class="brand-row"><div class="brand-logo">🛡️</div><div class="brand">SpendShield</div></div>',
            unsafe_allow_html=True
        )
        st.caption(f"Signed in as **{user['username']}**")
        st.divider()

        menu_options = {
            '🏠 Dashboard': 'Dashboard',
            '➕ Add Transaction': 'Add Transaction',
            '📋 Transaction History': 'Transaction History',
            '💰 Budget Management': 'Budget Management',
            '🎯 Financial Goals': 'Financial Goals',
            '📊 Financial Analytics': 'Financial Analytics',
            '📄 Financial Reports': 'Financial Reports',
            '🛡️ Risk Analysis': 'Risk Analysis',
            '🔍 Anomaly Detection': 'Anomaly Detection',
            '📈 Cash Flow Prediction': 'Cash Flow Prediction',
            '💡 Recommendations': 'Recommendations'
        }

        selected_menu = st.radio('WORKSPACE', list(menu_options.keys()))
        menu = menu_options[selected_menu]

        st.divider()
        st.markdown(
            '<div class="dash-card" style="padding:14px;text-align:center;">'
            '<div style="font-size:20px;">🎯</div>'
            '<div style="font-size:13px;font-weight:700;color:#f8fafc;margin-top:4px;">Smart Spending. Stronger Tomorrow.</div>'
            '<div style="font-size:11px;color:#8fa3c2;margin-top:2px;">Personal Financial Intelligence</div>'
            '</div>',
            unsafe_allow_html=True
        )

        if st.button('↪ Logout', use_container_width=True):
            logout_user(st.session_state)
            st.rerun()


    # --------------------------------------------------
    # DASHBOARD
    # --------------------------------------------------

    if menu == 'Dashboard':

        summary = get_financial_summary(user_id)
        transactions = get_transactions(user_id)
        current_month = date.today().strftime('%Y-%m')

        month_choices = ['This Month', 'All Time']
        if transactions:
            tx_all_df = pd.DataFrame(transactions)
            if 'date' in tx_all_df.columns:
                seen_months = sorted(
                    {str(d)[:7] for d in tx_all_df['date'].dropna() if len(str(d)) >= 7},
                    reverse=True
                )
                for m_str in seen_months:
                    if m_str != current_month and m_str not in month_choices:
                        month_choices.append(m_str)

        hdr_left, hdr_right = st.columns([4, 1.15])
        with hdr_left:
            st.markdown(
                f"<div style='font-size:28px;font-weight:800;color:#ffffff;'>Hello, {user['username']}!</div>"
                f"<div style='font-size:14px;color:#8fa3c2;margin-top:2px;'>"
                f"Here's your financial overview for {date.today().strftime('%B %Y')}. 📈</div>",
                unsafe_allow_html=True
            )
        with hdr_right:
            period_label = st.selectbox(
                'Period',
                month_choices,
                label_visibility='collapsed'
            )

        with st.expander('⚡ Quick-Add Transaction'):
            with st.form('quick_tx_form', clear_on_submit=True):
                q1, q2, q3, q4 = st.columns([1.1, 1.1, 1.3, 1.5])
                with q1:
                    q_type = st.selectbox('Type', ['expense', 'income'], key='q_type')
                with q2:
                    q_amount = st.number_input('Amount (₹)', min_value=1.0, step=100.0, key='q_amt')
                with q3:
                    q_cat = st.selectbox(
                        'Category',
                        ['Food', 'Shopping', 'Transport', 'Rent', 'Bills', 'Salary', 'Investment', 'Other'],
                        key='q_cat'
                    )
                with q4:
                    q_desc = st.text_input('Note', placeholder='e.g., Grocery / Bonus', key='q_desc')
                q_sub = st.form_submit_button('Add Entry', use_container_width=True)
            if q_sub:
                ok, msg = add_transaction(user_id, q_amount, q_type, q_cat, q_desc, str(date.today()))
                if ok:
                    st.success(msg)
                    st.rerun()
                else:
                    st.error(msg)

        st.markdown('<br>', unsafe_allow_html=True)

        target_ym = None
        if period_label == 'This Month':
            target_ym = current_month
        elif period_label != 'All Time':
            target_ym = period_label

        filtered_tx = transactions or []
        donut_categories = get_category_expenses(user_id)

        if target_ym and transactions:
            tx_df = pd.DataFrame(transactions)
            if 'date' in tx_df.columns:
                tx_df['_ym'] = tx_df['date'].astype(str).str.slice(0, 7)
                m_df = tx_df[tx_df['_ym'] == target_ym]
                if not m_df.empty and 'type' in m_df.columns and 'amount' in m_df.columns:
                    filtered_tx = m_df.drop(columns=['_ym']).to_dict('records')
                    inc_val = float(m_df[m_df['type'].str.lower() == 'income']['amount'].sum())
                    exp_val = float(m_df[m_df['type'].str.lower() == 'expense']['amount'].sum())
                    sav_val = inc_val - exp_val
                    exp_only = m_df[m_df['type'].str.lower() == 'expense']
                    if not exp_only.empty and 'category' in exp_only.columns:
                        donut_categories = (
                            exp_only.groupby('category', as_index=False)['amount']
                            .sum()
                            .rename(columns={'amount': 'total'})
                        )
                else:
                    inc_val = 0.0
                    exp_val = 0.0
                    sav_val = 0.0
                    donut_categories = pd.DataFrame(columns=['category', 'total'])
            else:
                inc_val = float(summary.get('total_income', 0) or 0)
                exp_val = float(summary.get('total_expenses', 0) or 0)
                sav_val = float(summary.get('balance', inc_val - exp_val) or 0)
        else:
            inc_val = float(summary.get('total_income', 0) or 0)
            exp_val = float(summary.get('total_expenses', 0) or 0)
            sav_val = float(summary.get('balance', inc_val - exp_val) or 0)

        savings_pct = (sav_val / inc_val * 100) if inc_val > 0 else 0.0

        # Row 1: 3 Gradient KPI Cards
        k1, k2, k3 = st.columns(3, gap='medium')
        with k1:
            st.markdown(
                f"<div class='kpi-card kpi-income'>"
                f"<div class='kpi-top'><span class='kpi-badge'>👛</span>Total Income</div>"
                f"<div class='kpi-value'>{money_compact(inc_val)}</div>"
                f"<div class='kpi-sub'>{period_label} inflow</div>"
                f"</div>",
                unsafe_allow_html=True
            )
        with k2:
            st.markdown(
                f"<div class='kpi-card kpi-expense'>"
                f"<div class='kpi-top'><span class='kpi-badge'>💳</span>Total Expenses</div>"
                f"<div class='kpi-value'>{money_compact(exp_val)}</div>"
                f"<div class='kpi-sub'>{period_label} outflow</div>"
                f"</div>",
                unsafe_allow_html=True
            )
        with k3:
            st.markdown(
                f"<div class='kpi-card kpi-savings'>"
                f"<div class='kpi-top'><span class='kpi-badge'>🐷</span>Savings</div>"
                f"<div class='kpi-value'>{money_compact(sav_val)}</div>"
                f"<div class='kpi-sub'>Savings rate: {savings_pct:.1f}%</div>"
                f"</div>",
                unsafe_allow_html=True
            )

        st.markdown('<br>', unsafe_allow_html=True)

        # Row 2: Spending Overview Donut + Monthly Trend Line
        mid_left, mid_right = st.columns([1.05, 1.35], gap='medium')

        with mid_left:
            st.markdown(
                "<div class='dash-card'><div class='card-header-row'>"
                "<span class='card-title-text'>Spending Overview</span>"
                "<span class='card-link-muted'>By Category</span></div>",
                unsafe_allow_html=True
            )
            show_spending_donut(donut_categories, exp_val)
            st.markdown("</div>", unsafe_allow_html=True)

        with mid_right:
            st.markdown(
                "<div class='dash-card'><div class='card-header-row'>"
                "<span class='card-title-text'>Monthly Trend</span>"
                "<span class='card-link-muted'>Income vs Expenses</span></div>",
                unsafe_allow_html=True
            )
            monthly_analysis = get_monthly_financial_analysis(user_id)
            show_monthly_trend_chart(monthly_analysis, height=235)
            st.markdown("</div>", unsafe_allow_html=True)

        # Row 3: Budget Overview + Recent Transactions + Milestone & Top Goal Card
        bot_left, bot_mid, bot_right = st.columns([1.15, 1.25, 0.85], gap='medium')

        budget_lookup_month = target_ym or current_month

        with bot_left:
            st.markdown(
                "<div class='dash-card'><div class='card-header-row'>"
                "<span class='card-title-text'>Budget Overview</span>"
                "<span class='card-link-muted'>Budget Management</span></div>",
                unsafe_allow_html=True
            )
            budget_df = get_budgets(user_id, budget_lookup_month)
            if budget_df is not None and not budget_df.empty:
                for _, row in budget_df.head(3).iterrows():
                    b_cat = row['category']
                    b_alloc = float(row['budget_amount'] or 0)
                    b_spent = float(row['spent'] or 0)
                    b_pct = float(row['usage_percentage'] or 0)
                    st.markdown(
                        f"<div style='display:flex;justify-content:space-between;font-size:13px;margin-top:6px;'>"
                        f"<span style='color:#e2e8f0;font-weight:600;'>{b_cat}</span>"
                        f"<span style='color:#94a3b8;'>{money_compact(b_spent)} / {money_compact(b_alloc)}</span>"
                        f"</div>",
                        unsafe_allow_html=True
                    )
                    st.progress(min(1.0, max(0.0, b_pct / 100)))
                    st.caption(f"{b_pct:.0f}% used")
            else:
                st.info('No monthly budgets set for this period. Open Budget Management to add limits.')
            st.markdown("</div>", unsafe_allow_html=True)

        with bot_mid:
            st.markdown(
                "<div class='dash-card'><div class='card-header-row'>"
                "<span class='card-title-text'>Recent Transactions</span>"
                "<span class='card-link-muted'>Latest Activity</span></div>",
                unsafe_allow_html=True
            )
            if filtered_tx:
                for tx in filtered_tx[:4]:
                    t_type = str(tx.get('type', 'expense')).lower()
                    t_amt = float(tx.get('amount', 0) or 0)
                    t_cat = tx.get('category', 'Other')
                    t_desc = tx.get('description') or t_cat
                    t_date = tx.get('date', '')
                    is_income = t_type == 'income'
                    amt_cls = 'tx-amt-pos' if is_income else 'tx-amt-neg'
                    amt_prefix = '+' if is_income else '-'
                    st.markdown(
                        f"<div class='tx-row'>"
                        f"<div class='tx-left'><div class='tx-icon'>{category_icon(t_cat)}</div>"
                        f"<div><div class='tx-name'>{t_desc}</div>"
                        f"<div class='tx-meta'>{t_date} · {t_cat}</div></div></div>"
                        f"<div class='{amt_cls}'>{amt_prefix}{money_compact(t_amt)}</div>"
                        f"</div>",
                        unsafe_allow_html=True
                    )
            else:
                st.info('No transactions recorded for this period.')
            st.markdown("</div>", unsafe_allow_html=True)

        with bot_right:
            health = calculate_financial_health(user_id)
            score = max(0, min(100, int(health.get('health_score', 0) or 0)))
            goals_list = get_goal_progress(user_id)
            active_goals = [g for g in goals_list if not g.get('completed')]
            top_goal = active_goals[0] if active_goals else (goals_list[0] if goals_list else None)

            headline = 'Great Job!' if sav_val > 0 else 'Stay on Track!'
            sub_msg = (
                f"Saved {money_compact(sav_val)} · Health {score}/100"
                if sav_val > 0
                else f"Health score: {score}/100 ({health.get('risk_level', 'Balanced')})"
            )
            goal_html = ''
            if top_goal:
                g_pct = min(100.0, max(0.0, float(top_goal.get('progress', 0) or 0)))
                goal_html = (
                    f"<div style='margin-top:12px;width:100%;background:rgba(15,23,42,0.55);"
                    f"border-radius:10px;padding:8px 10px;font-size:11.5px;color:#e2e8f0;'>"
                    f"🎯 <b>{top_goal.get('goal_name')}</b>: {g_pct:.0f}% "
                    f"({money_compact(top_goal.get('current_amount', 0))}/{money_compact(top_goal.get('target_amount', 0))})</div>"
                )

            st.markdown(
                f"<div class='trophy-card'>"
                f"<div style='font-size:40px;margin-bottom:6px;'>🏆</div>"
                f"<div style='font-size:19px;font-weight:800;color:#ffffff;'>{headline}</div>"
                f"<div style='font-size:12.5px;color:#dbeafe;margin-top:4px;line-height:1.4;'>{sub_msg}</div>"
                f"{goal_html}"
                f"</div>",
                unsafe_allow_html=True
            )


    # --------------------------------------------------
    # ADD TRANSACTION
    # --------------------------------------------------

    elif menu == 'Add Transaction':
        page_header('Add Transaction', 'Record single entries or bulk-import transactions from CSV.')

        single_tab, csv_tab = st.tabs(['Single Entry', 'Bulk CSV Import'])

        with single_tab:
            with st.container(border=True):
                with st.form('transaction_form', clear_on_submit=True):
                    transaction_type = st.selectbox('Transaction Type', ['income', 'expense'])
                    amount = st.number_input('Amount (₹)', min_value=0.01, step=100.0)
                    category = st.selectbox('Category', [
                        'Salary', 'Food', 'Shopping', 'Transport', 'Rent',
                        'Bills', 'Healthcare', 'Education', 'Entertainment',
                        'Investment', 'Other'
                    ])
                    description = st.text_input('Description', placeholder='Enter transaction details')
                    transaction_date = st.date_input('Transaction Date')
                    submitted = st.form_submit_button('Save Transaction', use_container_width=True)

                if submitted:
                    success, message = add_transaction(
                        user_id, amount, transaction_type, category, description, str(transaction_date)
                    )
                    if success:
                        st.success(message)
                    else:
                        st.error(message)

        with csv_tab:
            with st.container(border=True):
                st.caption('Required columns: `type` (`income`/`expense`), `amount`, `category`, `date` (`YYYY-MM-DD`). Optional: `description`.')
                sample_csv = (
                    "type,amount,category,description,date\n"
                    f"income,50000,Salary,Monthly Paycheck,{date.today().strftime('%Y-%m-%d')}\n"
                    f"expense,650,Food,Lunch,{date.today().strftime('%Y-%m-%d')}\n"
                ).encode('utf-8')
                st.download_button(
                    label='📄 Download Sample CSV Template',
                    data=sample_csv,
                    file_name='spendshield_sample_import.csv',
                    mime='text/csv'
                )

                uploaded_tx_csv = st.file_uploader('Upload Transaction CSV', type=['csv'], key='tx_csv_upload')
                if uploaded_tx_csv is not None:
                    try:
                        preview_df = pd.read_csv(uploaded_tx_csv)
                        uploaded_tx_csv.seek(0)
                        st.dataframe(preview_df.head(10), use_container_width=True, hide_index=True)
                    except Exception:
                        pass

                    if st.button('Import Valid Rows', use_container_width=True):
                        imported_count, row_errors = import_transactions_from_csv(uploaded_tx_csv, user_id)
                        if imported_count > 0:
                            st.success(f"Imported {imported_count} transaction(s) successfully.")
                        if row_errors:
                            for err in row_errors[:10]:
                                st.warning(err)
                        if imported_count > 0 and not row_errors:
                            st.rerun()


    # --------------------------------------------------
    # TRANSACTION HISTORY
    # --------------------------------------------------

    elif menu == 'Transaction History':
        page_header('Transaction History', 'Search, view, and manage your financial transactions.')
        transactions = get_transactions(user_id)
        if transactions:
            search_query = st.text_input('Search transactions by category or description', placeholder='e.g., Food, Salary, Rent')
            df = pd.DataFrame(transactions)
            if search_query.strip():
                q = search_query.strip().lower()
                mask = df.apply(lambda r: q in str(r.get('category', '')).lower() or q in str(r.get('description', '')).lower(), axis=1)
                df = df[mask]

            st.dataframe(df, use_container_width=True, hide_index=True)
            selected_id = st.selectbox('Select Transaction ID', [row['transaction_id'] for row in transactions])
            if st.button('Delete Transaction'):
                success, message = delete_transaction(selected_id, user_id)
                if success:
                    st.success(message)
                    st.rerun()
                else:
                    st.error(message)
        else:
            st.info('No transactions found.')


    # --------------------------------------------------
    # BUDGET MANAGEMENT
    # --------------------------------------------------

    elif menu == 'Budget Management':
        page_header('Budget Management', 'Set monthly spending limits and monitor expenses.')
        available_months = [
            (date.today().replace(day=1) - pd.DateOffset(months=i)).strftime('%Y-%m')
            for i in range(12)
        ]
        selected_month = st.selectbox('Select Budget Month', available_months)

        section_title('Create Monthly Budget')
        with st.container(border=True):
            with st.form('create_budget_form', clear_on_submit=True):
                budget_category = st.selectbox('Select Category', [
                    'Food', 'Shopping', 'Transport', 'Rent', 'Bills',
                    'Healthcare', 'Education', 'Entertainment', 'Other'
                ])
                budget_amount = st.number_input('Monthly Budget Amount (₹)', min_value=1.0, step=500.0)
                budget_submit = st.form_submit_button('Save Budget', use_container_width=True)

            if budget_submit:
                if set_budget(user_id, budget_category, budget_amount, selected_month):
                    st.success('Budget saved successfully!')
                    st.rerun()
                else:
                    st.error('Unable to save budget.')

        section_title('Monthly Budget Overview')
        budget_summary = get_budget_summary(user_id, selected_month)
        total_budget = float(budget_summary.get('total_budget', 0) or 0)
        total_spent = float(budget_summary.get('total_spent', 0) or 0)
        remaining = float(budget_summary.get('remaining', 0) or 0)
        usage = float(budget_summary.get('usage_percentage', 0) or 0)

        b1, b2, b3, b4 = st.columns(4)
        b1.metric('TOTAL BUDGET', money(total_budget))
        b2.metric('TOTAL SPENT', money(total_spent))
        b3.metric('REMAINING', money(remaining))
        b4.metric('BUDGET USED', f'{usage:.1f}%')
        st.progress(min(1.0, max(0.0, usage / 100)))

        section_title('Category-wise Budget Tracking')
        budget_df = get_budgets(user_id, selected_month)
        if budget_df is not None and not budget_df.empty:
            for _, row in budget_df.iterrows():
                category_usage = float(row['usage_percentage'])
                with st.container(border=True):
                    st.markdown(f"### {row['category']}")
                    c1, c2, c3 = st.columns(3)
                    c1.metric('Budget', money(row['budget_amount']))
                    c2.metric('Spent', money(row['spent']))
                    c3.metric('Remaining', money(row['remaining']))
                    st.progress(min(1.0, max(0.0, category_usage / 100)))
                    st.caption(f'Budget usage: {category_usage:.2f}%')
                    if category_usage >= 100:
                        st.error('🚨 Budget exceeded!')
                    elif category_usage >= 80:
                        st.warning('⚠️ Budget usage is above 80%.')
                    else:
                        st.success('✅ Spending is on track.')

            section_title('Manage Existing Budgets')
            budget_options = {
                f"{row['category']} - {money(row['budget_amount'])} (ID: {row['budget_id']})": int(row['budget_id'])
                for _, row in budget_df.iterrows()
            }
            selected_budget = st.selectbox('Select Budget to Delete', list(budget_options.keys()))
            if st.button('Delete Selected Budget'):
                if delete_budget(user_id, budget_options[selected_budget]):
                    st.success('Budget deleted successfully.')
                    st.rerun()
                else:
                    st.error('Unable to delete this budget.')
        else:
            st.info('No budgets found for this month. Create your first budget above.')


    # --------------------------------------------------
    # FINANCIAL GOALS
    # --------------------------------------------------

    elif menu == 'Financial Goals':
        page_header('Financial Goals', 'Create savings goals, track progress, and reach target dates.')
        section_title('Add New Savings Goal')
        with st.container(border=True):
            with st.form('create_goal_form', clear_on_submit=True):
                goal_name = st.text_input('Goal Name', placeholder='e.g., Emergency Fund, Laptop, Vacation')
                g_col1, g_col2, g_col3 = st.columns(3)
                with g_col1:
                    target_amount = st.number_input('Target Amount (₹)', min_value=1.0, step=1000.0)
                with g_col2:
                    initial_saved = st.number_input('Initial Saved Amount (₹)', min_value=0.0, step=500.0)
                with g_col3:
                    target_date = st.date_input('Target Date', value=date.today() + timedelta(days=180))
                goal_submit = st.form_submit_button('Create Savings Goal', use_container_width=True)

            if goal_submit:
                try:
                    create_goal(user_id, goal_name, target_amount, target_date, current_amount=initial_saved)
                    st.success('Savings goal created!')
                    st.rerun()
                except ValueError as exc:
                    st.error(str(exc))

        section_title('Your Savings Goals')
        goals_progress = get_goal_progress(user_id)
        if goals_progress:
            total_target = sum(g['target_amount'] for g in goals_progress)
            total_saved = sum(g['current_amount'] for g in goals_progress)
            total_remaining = sum(g['remaining'] for g in goals_progress)
            overall_pct = min(100.0, (total_saved / total_target) * 100) if total_target > 0 else 0.0

            o1, o2, o3, o4 = st.columns(4)
            o1.metric('TOTAL GOAL TARGET', money(total_target))
            o2.metric('TOTAL SAVED', money(total_saved))
            o3.metric('REMAINING TO SAVE', money(total_remaining))
            o4.metric('OVERALL PROGRESS', f'{overall_pct:.1f}%')
            st.markdown('<br>', unsafe_allow_html=True)

            for goal in goals_progress:
                goal_id = int(goal['goal_id'])
                progress_pct = float(goal['progress'])
                remaining_amt = float(goal['remaining'])
                saved_amt = float(goal['current_amount'])
                target_amt = float(goal['target_amount'])

                with st.container(border=True):
                    top_left, top_right = st.columns([3, 1])
                    with top_left:
                        st.markdown(f"### 🎯 {goal['goal_name']}")
                        st.caption(f"Target Date: **{goal['target_date']}**")
                    with top_right:
                        if goal['completed']:
                            st.success('✅ Goal Completed')
                        else:
                            st.info(f"{progress_pct:.1f}% Complete")

                    m1, m2, m3 = st.columns(3)
                    m1.metric('Saved Amount', money(saved_amt))
                    m2.metric('Target Amount', money(target_amt))
                    m3.metric('Remaining Savings', money(remaining_amt))
                    st.progress(min(1.0, max(0.0, progress_pct / 100)))
                    st.caption(f"Progress: {progress_pct:.2f}% | Remaining: {money(remaining_amt)}")

                    u_col, d_col = st.columns([2, 1])
                    with u_col:
                        with st.form(f"update_goal_form_{goal_id}"):
                            new_saved = st.number_input(
                                'Update Saved Amount (₹)', min_value=0.0, value=saved_amt,
                                step=500.0, key=f"saved_input_{goal_id}"
                            )
                            update_btn = st.form_submit_button('Update Saved Amount')
                        if update_btn:
                            try:
                                if update_saved_amount(goal_id, user_id, new_saved):
                                    st.success('Saved amount updated!')
                                    st.rerun()
                                else:
                                    st.error('Unable to update saved amount.')
                            except ValueError as exc:
                                st.error(str(exc))

                    with d_col:
                        st.markdown('<br>', unsafe_allow_html=True)
                        if st.button('🗑️ Delete Goal', key=f"delete_goal_{goal_id}"):
                            if delete_goal(goal_id, user_id):
                                st.success('Savings goal deleted.')
                                st.rerun()
                            else:
                                st.error('Unable to delete savings goal.')
        else:
            st.info('No savings goals yet. Create your first goal above.')


    # --------------------------------------------------
    # FINANCIAL ANALYTICS
    # --------------------------------------------------

    elif menu == 'Financial Analytics':
        page_header('Financial Analytics', 'Understand your income, expenses and savings.')
        summary = get_financial_summary(user_id)
        categories = get_category_expenses(user_id)
        monthly_analysis = get_monthly_financial_analysis(user_id)
        average_expenses = get_average_monthly_expenses(user_id)
        highest_category = get_highest_spending_category(user_id)

        section_title('Financial Performance Indicators')
        k1, k2, k3 = st.columns(3)
        k1.metric('TOTAL INCOME', money(summary.get('total_income', 0) or 0))
        k2.metric('TOTAL EXPENSES', money(summary.get('total_expenses', 0) or 0))
        k3.metric('AVG MONTHLY EXPENSE', money(average_expenses or 0))
        st.markdown('<br>', unsafe_allow_html=True)

        if highest_category:
            st.info(f"Highest spending category: **{highest_category}**")

        c_left, c_right = st.columns([1.4, 1], gap='large')
        with c_left:
            section_title('Monthly Income vs Expenses')
            show_monthly_trend_chart(monthly_analysis, height=340)
        with c_right:
            section_title('Expense Breakdown by Category')
            show_category_chart(categories)

        insights = get_financial_health_insights(user_id)
        if insights:
            section_title('Key Insights')
            for item in insights:
                st.write(f"• {item}")


    # --------------------------------------------------
    # FINANCIAL REPORTS
    # --------------------------------------------------

    elif menu == 'Financial Reports':
        page_header('Financial Reports', 'Download CSV and PDF summaries of your financial activity.')
        summary = get_financial_summary(user_id)
        transactions = get_transactions(user_id)
        monthly_data = get_monthly_financial_analysis(user_id)
        category_data = get_category_expenses(user_id)

        r1, r2, r3 = st.columns(3)
        r1.metric('TOTAL INCOME', money(summary.get('total_income', 0) or 0))
        r2.metric('TOTAL EXPENSES', money(summary.get('total_expenses', 0) or 0))
        r3.metric('NET BALANCE', money(summary.get('balance', 0) or 0))
        st.markdown('<br>', unsafe_allow_html=True)

        d1, d2 = st.columns(2)
        with d1:
            csv_data = create_csv_report(transactions)
            st.download_button(
                label='📥 Download CSV Report',
                data=csv_data if csv_data is not None else b'',
                file_name=f'spendshield_report_{user_id}.csv',
                mime='text/csv',
                use_container_width=True
            )
        with d2:
            pdf_data = create_pdf_report(
                transactions=transactions,
                summary=summary,
                monthly_data=monthly_data,
                category_data=category_data
            )
            st.download_button(
                label='📄 Download PDF Report',
                data=pdf_data if pdf_data is not None else b'',
                file_name=f'spendshield_report_{user_id}.pdf',
                mime='application/pdf',
                use_container_width=True
            )


    # --------------------------------------------------
    # RISK ANALYSIS
    # --------------------------------------------------

    elif menu == 'Risk Analysis':
        page_header('Risk Analysis', 'Evaluate spending stability and financial risk indicators.')
        health = calculate_financial_health(user_id)
        score = max(0, min(100, int(health.get('health_score', 0) or 0)))
        st.metric('FINANCIAL HEALTH SCORE', f'{score}/100')
        st.progress(score)
        st.write(f"Risk Level: **{health.get('risk_level', 'Not available')}**")
        risks = health.get('risks', [])
        if risks:
            section_title('Identified Risks')
            for risk in risks:
                st.warning(risk)
        else:
            st.success('No significant financial risks detected.')


    # --------------------------------------------------
    # ANOMALY DETECTION
    # --------------------------------------------------

    elif menu == 'Anomaly Detection':
        page_header('Anomaly Detection', 'Spot unusual or outlier transactions in your spending.')
        anomalies = detect_spending_anomalies(user_id)
        if anomalies is not None and (
            (isinstance(anomalies, pd.DataFrame) and not anomalies.empty)
            or (isinstance(anomalies, list) and len(anomalies) > 0)
        ):
            st.dataframe(pd.DataFrame(anomalies), use_container_width=True, hide_index=True)
        else:
            st.info('No spending anomalies detected.')


    # --------------------------------------------------
    # CASH FLOW PREDICTION
    # --------------------------------------------------

    elif menu == 'Cash Flow Prediction':
        page_header('Cash Flow Prediction', 'Estimate upcoming monthly expenses based on historical trends.')
        prediction = predict_monthly_expenses(user_id)
        if isinstance(prediction, dict):
            st.metric('PREDICTED NEXT MONTH EXPENSE', money(prediction.get('predicted_expense', 0) or 0))
            if prediction.get('note'):
                st.caption(prediction['note'])
        else:
            st.metric('PREDICTED NEXT MONTH EXPENSE', money(prediction or 0))


    # --------------------------------------------------
    # RECOMMENDATIONS
    # --------------------------------------------------

    elif menu == 'Recommendations':
        page_header('Recommendations', 'Actionable tips based on your spending and savings habits.')
        recs = generate_recommendations(user_id)
        if recs:
            for rec in recs:
                st.info(rec)
        else:
            st.info('Add transactions to generate personalized recommendations.')
import streamlit as st
import requests
import plotly.graph_objects as go

# --- PAGE CONFIGURATION ---
st.set_page_config(
    page_title="RiskGuard AI | Loan Application",
    page_icon="🏦",
    layout="wide", # Changed to 'wide' as requested
    initial_sidebar_state="collapsed"
)

# --- SESSION STATE INITIALIZATION ---
if 'submitted' not in st.session_state:
    st.session_state['submitted'] = False
if 'result' not in st.session_state:
    st.session_state['result'] = {}
if 'input_data' not in st.session_state:
    st.session_state['input_data'] = {}

# --- DARK MODE CSS STYLING ---
st.markdown("""
    <style>
    .stApp { color: #FFFFFF; }
    
    /* Metrics and Cards */
    .metric-card {
        background-color: #262730;
        border: 1px solid #3b3c46;
        border-radius: 10px;
        padding: 20px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.3);
    }
    
    /* Read-Only Summary Data */
    .summary-item {
        background-color: #1e1e24;
        padding: 10px;
        border-radius: 5px;
        margin-bottom: 5px;
        border-left: 3px solid #4CAF50;
    }
    .summary-label { font-size: 12px; color: #a0a0a0; }
    .summary-val { font-size: 16px; font-weight: bold; color: white; }

    /* Result Banners */
    .status-approved {
        background-color: #0f5132; color: #d1e7dd; padding: 20px;
        border-radius: 10px; border: 1px solid #146c43; text-align: center;
        font-weight: bold; font-size: 24px; margin-bottom: 20px;
    }
    .status-rejected {
        background-color: #842029; color: #f8d7da; padding: 20px;
        border-radius: 10px; border: 1px solid #b02a37; text-align: center;
        font-weight: bold; font-size: 24px; margin-bottom: 20px;
    }
    </style>
    """, unsafe_allow_html=True)

# --- HELPER FUNCTION: RESET APP ---
def reset_app():
    st.session_state['submitted'] = False
    st.session_state['result'] = {}
    st.session_state['input_data'] = {}

# ==========================================
# VIEW 1: THE INPUT FORM
# ==========================================
if not st.session_state['submitted']:
    st.title("🏦 BNPL Credit Application")
    st.markdown("### AI-Powered Risk Assessment System")
    st.markdown("Please fill out the applicant details below.")
    st.divider()

    with st.form("application_form"):
        # ROW 1: Personal Info
        st.subheader("👤 Applicant Profile")
        c1, c2, c3 = st.columns(3)
        with c1:
            age = st.number_input("Age", 18, 100, 28)
        with c2:
            gender = st.selectbox("Gender", ["Male", "Female", "Non-Binary"])
        with c3:
            income = st.number_input("Annual Income ($)", 10000, 500000, 65000, step=1000)

        st.markdown("---")

        # ROW 2: Transaction Info
        st.subheader("💳 Transaction Details")
        c4, c5, c6 = st.columns(3)
        with c4:
            amount = st.number_input("Loan Amount ($)", 50, 10000, 1200, step=50)
        with c5:
            category = st.selectbox("Purchase Category", ["Electronics", "Fashion", "Groceries", "Home & Furniture", "Travel", "Beauty"])
        with c6:
            provider = st.selectbox("BNPL Provider", ["Klarna", "Afterpay", "Sezzle"])

        st.markdown("---")

        # ROW 3: Credit History
        c7, c8 = st.columns([1, 2])
        with c7:
            credit_score = st.slider("FICO Credit Score", 300, 850, 680)
        with c8:
            st.info("💡 **Note:** Credit scores below 600 significantly increase rejection probability.")

        st.write("")
        submit_btn = st.form_submit_button("Submit Application 🚀", type="primary", use_container_width=True)

    # LOGIC: Handle Submission
    if submit_btn:
        payload = {
            "customer_age": age,
            "annual_income": income,
            "credit_score": credit_score,
            "purchase_amount": amount,
            "gender": gender,
            "purchase_category": category,
            "bnpl_provider": provider
        }
        
        try:
            with st.spinner("Processing Application..."):
                response = requests.post("http://127.0.0.1:8000/predict_risk", json=payload)
            
            if response.status_code == 200:
                # Save to Session State
                st.session_state['result'] = response.json()
                st.session_state['input_data'] = payload
                st.session_state['submitted'] = True # This triggers the view switch
                st.rerun() # Force reload to show View 2
            else:
                st.error(f"API Error: {response.text}")
        except Exception as e:
            st.error(f"Connection Failed: {e}")

# ==========================================
# VIEW 2: THE RESULTS DASHBOARD
# ==========================================
else:
    # Retrieve data from memory
    result = st.session_state['result']
    data = st.session_state['input_data']
    
    risk_score = result['risk_score']
    status = result['status']
    explanation = result['explanation']

    # 1. Top Bar: Header & Back Button
    col_head, col_btn = st.columns([4, 1])
    with col_head:
        st.title("📊 Application Result")
    with col_btn:
        st.button("Start New Application ↺", on_click=reset_app, type="secondary")

    st.divider()

    # 2. Main Layout
    col_left, col_right = st.columns([1, 2])

    # LEFT COLUMN: The Input Summary (Read Only)
    with col_left:
        st.subheader("📝 Application Details")
        st.markdown(f"""
        <div class="metric-card">
            <div class="summary-item"><div class="summary-label">APPLICANT</div><div class="summary-val">{data['customer_age']} yrs | {data['gender']}</div></div>
            <div class="summary-item"><div class="summary-label">INCOME</div><div class="summary-val">${data['annual_income']:,}</div></div>
            <div class="summary-item"><div class="summary-label">CREDIT SCORE</div><div class="summary-val">{data['credit_score']}</div></div>
            <hr style="border-color: #444;">
            <div class="summary-item"><div class="summary-label">REQUEST AMOUNT</div><div class="summary-val">${data['purchase_amount']:,}</div></div>
            <div class="summary-item"><div class="summary-label">PURCHASE</div><div class="summary-val">{data['purchase_category']}</div></div>
            <div class="summary-item"><div class="summary-label">PROVIDER</div><div class="summary-val">{data['bnpl_provider']}</div></div>
        </div>
        """, unsafe_allow_html=True)

    # RIGHT COLUMN: The Decision Engine
    with col_right:
        st.subheader("🤖 AI Decision")
        
        # Status Banner
        if status == "APPROVE":
            st.markdown('<div class="status-approved">✅ APPROVED</div>', unsafe_allow_html=True)
            gauge_color = "#00e676"
        else:
            st.markdown('<div class="status-rejected">❌ REJECTED</div>', unsafe_allow_html=True)
            gauge_color = "#ff1744"

        # Gauge Chart
        fig = go.Figure(go.Indicator(
            mode = "gauge+number",
            value = risk_score * 100,
            number = {'suffix': "%", 'font': {'size': 40, 'color': 'white'}},
            title = {'text': "Risk Probability", 'font': {'size': 18, 'color': 'white'}},
            gauge = {
                'axis': {'range': [0, 100], 'tickwidth': 1, 'tickcolor': "white"},
                'bar': {'color': gauge_color},
                'bgcolor': "#262730",
                'borderwidth': 2,
                'bordercolor': "#3b3c46",
                'steps': [
                    {'range': [0, 30], 'color': "rgba(0, 230, 118, 0.1)"},
                    {'range': [30, 100], 'color': "rgba(255, 23, 68, 0.1)"}
                ],
            }
        ))
        fig.update_layout(height=300, margin=dict(l=30,r=30,t=50,b=20), paper_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig, use_container_width=True)

        # Explanation Box
        st.info(f"**Analysis:** {explanation}")
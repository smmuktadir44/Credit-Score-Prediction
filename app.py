import streamlit as st
import pandas as pd
import joblib
import json

# ----------------------------
# Page Configuration
# ----------------------------
st.set_page_config(
    page_title="Credit Score Predictor",
    page_icon="💳",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
    <style>
    .main {
        background: linear-gradient(135deg, #0f2027 0%, #203a43 50%, #2c5364 100%);
    }
    .stApp {
        background: linear-gradient(135deg, #e0eafc 0%, #cfdef3 100%);
    }
    .big-font {
        font-size: 50px !important;
        font-weight: bold;
        color: #0f172a;
        text-align: center;
    }
    .subtitle {
        font-size: 20px;
        color: #334155;
        text-align: center;
        margin-bottom: 30px;
    }
    .stButton>button {
        width: 100%;
        background: linear-gradient(90deg, #6366f1 0%, #8b5cf6 50%, #d946ef 100%);
        color: white;
        font-size: 20px;
        font-weight: bold;
        padding: 15px;
        border-radius: 10px;
        border: none;
        transition: transform 0.2s;
    }
    .stButton>button:hover {
        transform: scale(1.05);
        box-shadow: 0 10px 20px rgba(139, 92, 246, 0.4);
    }
    .prediction-card {
        padding: 30px;
        border-radius: 15px;
        margin: 20px 0;
        text-align: center;
        box-shadow: 0 8px 16px rgba(0,0,0,0.1);
    }
    .good-card {
        background: linear-gradient(135deg, #d4fc79 0%, #96e6a1 100%);
        border-left: 8px solid #059669;
    }
    .poor-card {
        background: linear-gradient(135deg, #fa709a 0%, #fee140 100%);
        border-left: 8px solid #dc2626;
    }
    .standard-card {
        background: linear-gradient(135deg, #ffecd2 0%, #fcb69f 100%);
        border-left: 8px solid #ea580c;
    }
    div[data-testid="stMetricValue"] {
        font-size: 28px;
        font-weight: bold;
    }
    .sidebar .sidebar-content {
        background: linear-gradient(180deg, #6366f1 0%, #8b5cf6 100%);
    }
    h1, h2, h3 {
        color: #0f172a;
    }
    </style>
""", unsafe_allow_html=True)

# ----------------------------
# Load Model & Features
# ----------------------------
@st.cache_resource
def load_assets():
    model = joblib.load("random_forest.pkl")
    with open("final_feature.json", "r") as f:
        data = json.load(f)
    model_features = [item["Feature"] for item in data]
    return model, model_features


try:
    model, model_features = load_assets()
    with st.sidebar:
        st.success(f"✅ Model loaded: {len(model_features)} features")
except Exception as e:
    st.error(f"❌ Error loading model: {e}")
    st.stop()


# ----------------------------
# User Input
# ----------------------------
# ----------------------------
# User Input
# ----------------------------
def get_user_input():
    with st.sidebar:
        st.markdown("## 📋 Financial Details")
        st.markdown("---")
        
        # Create tabs for organized input
        tab1, tab2, tab3 = st.tabs(["💰 Income & Debt", "💳 Credit Info", "📊 Behavior"])
        
        with tab1:
            st.markdown("#### Income Information")
            monthly_salary = st.number_input("💵 Monthly Inhand Salary", 0, 1_000_000, value=30000)
            annual_income = st.number_input("📈 Annual Income", 0, 10_000_000, value=360000)
            monthly_balance = st.number_input("💰 Monthly Balance", 0, 1_000_000, value=10000)
            
            st.markdown("#### Debt Information")
            outstanding_debt = st.number_input("💸 Outstanding Debt", 0, 1_000_000, value=50000)
            total_emi = st.number_input("📊 Total EMI per Month", 0, 1_000_000, value=5000)
            num_loans = st.number_input("🏦 Number of Loans", 0, 50, value=1)
        
        with tab2:
            st.markdown("#### Account Information")
            bank_accounts = st.number_input("🏛️ Number of Bank Accounts", 0, 20, value=2)
            credit_cards = st.number_input("💳 Number of Credit Cards", 0, 20, value=1)
            
            st.markdown("#### Credit Details")
            credit_mix = st.selectbox("🎯 Credit Mix", ["Standard", "Good", "Poor"], index=0)
            utilization_ratio = st.slider("📊 Credit Utilization Ratio (%)", 0, 100, value=30)
            credit_inquiries = st.number_input("🔍 Number of Credit Enquiries", 0, 50, value=2)
            history_age = st.number_input("⏱️ Credit History Age (Months)", 0, 1_000, value=24)
            changed_limit = st.number_input("📈 Changed Credit Limit", -100_000, 100_000, value=0)
        
        with tab3:
            st.markdown("#### Payment Behavior")
            interest_rate = st.slider("💹 Interest Rate (%)", 0, 50, value=10)
            delay_due_date = st.number_input("⏰ Delay From Due Date (Days)", 0, 100, value=0)
            delayed_payments = st.number_input("⚠️ Number of Delayed Payments", 0, 100, value=0)
            payment_min_amt = st.selectbox("💵 Payment of Minimum Amount", ["Yes", "No", "NM"], index=0)
            
            st.markdown("#### Loan Types")
            loan_types = st.multiselect(
                "🏠 Types of Loan",
                [
                    "Auto Loan",
                    "Credit-Builder Loan",
                    "Debt Consolidation Loan",
                    "Home Equity Loan",
                    "Mortgage Loan",
                    "Not Specified",
                    "Payday Loan",
                    "Personal Loan",
                    "Student Loan",
                ],
                default=["Personal Loan"]
            )
            
            pay_behaviour = st.selectbox(
                "💸 Payment Behaviour",
                [
                    "Pay_Behav_High_spent_Large_value_payments",
                    "Pay_Behav_High_spent_Medium_value_payments",
                    "Pay_Behav_High_spent_Small_value_payments",
                    "Pay_Behav_Low_spent_Large_value_payments",
                    "Pay_Behav_Low_spent_Medium_value_payments",
                    "Pay_Behav_Low_spent_Small_value_payments",
                ],
                index=1
            )

    # ----------------------------
    # Base Feature Dictionary
    # ----------------------------
    user_data = {
        "Monthly_Inhand_Salary": monthly_salary,
        "Num_Bank_Accounts": bank_accounts,
        "Num_Credit_Card": credit_cards,
        "Interest_Rate": interest_rate,
        "Delay_from_due_date": delay_due_date,
        "Num_of_Delayed_Payment": delayed_payments,
        "Num_Credit_Inquiries": credit_inquiries,
        "Credit_Utilization_Ratio": utilization_ratio / 100,  # Convert percentage to decimal
        "Total_EMI_per_month": total_emi,
        "Monthly_Balance": monthly_balance,
        "Annual_Income": annual_income,
        "Num_of_Loan": num_loans,
        "Changed_Credit_Limit": changed_limit,
        "Outstanding_Debt": outstanding_debt,
        "Credit_History_Age_Months": history_age,
    }

    # ----------------------------
    # One-Hot Encoding
    # ----------------------------
    for mix in ["Standard", "Good", "Poor"]:
        user_data[f"Credit_Mix_{mix}"] = 1 if credit_mix == mix else 0

    for p in ["Yes", "No", "NM"]:
        user_data[f"Payment_of_Min_Amount_{p}"] = 1 if payment_min_amt == p else 0

    all_loans = [
        "Auto Loan",
        "Credit-Builder Loan",
        "Debt Consolidation Loan",
        "Home Equity Loan",
        "Mortgage Loan",
        "Not Specified",
        "Payday Loan",
        "Personal Loan",
        "Student Loan",
    ]
    for loan in all_loans:
        user_data[loan] = 1 if loan in loan_types else 0

    pay_behav_cols = [
        "Pay_Behav_High_spent_Large_value_payments",
        "Pay_Behav_High_spent_Medium_value_payments",
        "Pay_Behav_High_spent_Small_value_payments",
        "Pay_Behav_Low_spent_Large_value_payments",
        "Pay_Behav_Low_spent_Medium_value_payments",
        "Pay_Behav_Low_spent_Small_value_payments",
    ]

    for col in pay_behav_cols:
        user_data[col] = 1 if pay_behaviour == col else 0

    # ----------------------------
    # Optional Engineered Features
    # ----------------------------
    if "Debt_to_Income" in model_features:
        # Handle division by zero more gracefully
        user_data["Debt_to_Income"] = (
            outstanding_debt / annual_income if annual_income > 0 else 0
        )

    if "Loan_to_Income" in model_features:
        user_data["Loan_to_Income"] = (
            num_loans / annual_income if annual_income > 0 else 0
        )

    if "Disposable_Income" in model_features:
        user_data["Disposable_Income"] = monthly_salary - total_emi

    return pd.DataFrame([user_data])


# ----------------------------
# Main App
# ----------------------------
# Header
st.markdown('<p class="big-font">💳 Credit Score Predictor</p>', unsafe_allow_html=True)
st.markdown('<p class="subtitle">Predict your credit score category with AI-powered analysis</p>', unsafe_allow_html=True)

# Info cards
col1, col2, col3 = st.columns(3)
with col1:
    st.info("📊 **Accurate Prediction**\n\nUsing Random Forest ML Model")
with col2:
    st.info("🔒 **Secure & Private**\n\nYour data stays on your device")
with col3:
    st.info("⚡ **Instant Results**\n\nGet predictions in seconds")

st.markdown("---")

input_df = get_user_input()
final_df = input_df.reindex(columns=model_features, fill_value=0)

# Center the button
col1, col2, col3 = st.columns([1, 2, 1])
with col2:
    predict_button = st.button("🎯 Predict My Credit Score", type="primary")

if predict_button:
    try:
        with st.spinner("🔮 Analyzing your credit profile..."):
            prediction = model.predict(final_df)
            result_label = prediction[0]

        st.markdown("---")
        
        # Display result with custom styling
        if result_label == 0:
            st.markdown("""
                <div class="prediction-card good-card">
                    <h1>✅ GOOD CREDIT SCORE</h1>
                    <p style="font-size: 18px; margin-top: 20px;">
                        Congratulations! Your credit profile looks healthy. 
                        Keep maintaining good financial habits to stay on track.
                    </p>
                </div>
            """, unsafe_allow_html=True)
            
            # Metrics
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Score Category", "Good", "✅")
            with col2:
                st.metric("Loan Approval", "High", "📈")
            with col3:
                st.metric("Interest Rates", "Low", "💰")
            with col4:
                st.metric("Credit Limit", "High", "📊")
                
        elif result_label == 1:
            st.markdown("""
                <div class="prediction-card poor-card">
                    <h1>⚠️ POOR CREDIT SCORE</h1>
                    <p style="font-size: 18px; margin-top: 20px;">
                        Your credit needs attention. Focus on improving payment history, 
                        reducing debt, and maintaining lower credit utilization.
                    </p>
                </div>
            """, unsafe_allow_html=True)
            
            # Improvement tips
            st.markdown("### 💡 Improvement Tips")
            col1, col2 = st.columns(2)
            with col1:
                st.warning("✓ Pay bills on time\n\n✓ Reduce credit utilization\n\n✓ Avoid new credit inquiries")
            with col2:
                st.warning("✓ Pay down existing debt\n\n✓ Keep old accounts open\n\n✓ Review credit report regularly")
                
        elif result_label == 2:
            st.markdown("""
                <div class="prediction-card standard-card">
                    <h1>📊 STANDARD CREDIT SCORE</h1>
                    <p style="font-size: 18px; margin-top: 20px;">
                        Your credit is acceptable, but there's room for improvement. 
                        Follow best practices to elevate your score to "Good".
                    </p>
                </div>
            """, unsafe_allow_html=True)
            
            # Metrics
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Score Category", "Standard", "⚡")
            with col2:
                st.metric("Loan Approval", "Moderate", "📊")
            with col3:
                st.metric("Interest Rates", "Average", "💵")
            with col4:
                st.metric("Credit Limit", "Medium", "📈")
        else:
            st.info(f"Predicted Credit Score: {result_label}")

        # Display probabilities if available
        try:
            probabilities = model.predict_proba(final_df)[0]
            st.markdown("---")
            st.markdown("### 📈 Prediction Confidence")
            
            col1, col2, col3 = st.columns(3)
            prob_labels = ['Good', 'Poor', 'Standard']
            colors = ['#059669', '#dc2626', '#ea580c']
            
            for i, (col, label, prob, color) in enumerate(zip([col1, col2, col3], prob_labels, probabilities, colors)):
                with col:
                    st.markdown(f"""
                        <div style="text-align: center; padding: 20px; background: {color}20; border-radius: 10px; border: 2px solid {color};">
                            <h3 style="color: {color}; margin: 0;">{label}</h3>
                            <h1 style="color: {color}; margin: 10px 0;">{prob*100:.1f}%</h1>
                        </div>
                    """, unsafe_allow_html=True)
        except:
            pass

        # Expandable section for input details
        with st.expander("🔍 View Detailed Input Data"):
            st.dataframe(final_df.T.style.background_gradient(cmap='coolwarm'), use_container_width=True)
            
    except Exception as e:
        st.error(f"❌ Prediction failed: {e}")
        st.write("Please check your input values and try again.")

# Footer
st.markdown("---")
st.markdown("""
    <div style="text-align: center; color: #64748b; padding: 20px;">
        <p>🔒 Your data is processed locally and never stored or shared.</p>
        <p>📧 For support or feedback, contact us at support@creditscore.ai</p>
    </div>
""", unsafe_allow_html=True)
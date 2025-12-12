import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import random

# ==========================================
# 1. PAGE SETUP
# ==========================================

st.set_page_config(page_title="SpendSense", page_icon="spendsenselogo.png", layout="wide")

# Initialize Session State
if 'salary' not in st.session_state: st.session_state.salary = 0
if 'bud_food' not in st.session_state: st.session_state.bud_food = 0
if 'bud_trans' not in st.session_state: st.session_state.bud_trans = 0
if 'bud_fun' not in st.session_state: st.session_state.bud_fun = 0
if 'bud_util' not in st.session_state: st.session_state.bud_util = 0
if 'app_mode' not in st.session_state: st.session_state.app_mode = 'login'

# ==========================================
# 2. VIBRANT NEON CSS STYLING
# ==========================================
st.markdown("""
    <style>
        /* --- GLOBAL TEXT SIZE --- */
        html, body, [class*="css"] { font-size: 16px !important; font-family: 'Segoe UI', sans-serif; }
        .stTextInput input, .stNumberInput input { font-size: 16px !important; }
        
        /* --- REMOVE TOP PADDING --- */
        .block-container {
            padding-top: 1rem !important;
            padding-bottom: 5rem;
        }

        /* ============================================= */
        /* IMAGE STYLING (DIFFERENTIATED)       */
        /* ============================================= */

        /* 1. LOGIN DASHBOARD IMAGE (Main Screen) */
        /* Targets images in the main content area only */
        .block-container div[data-testid="stImage"] img {
            display: block !important;
            margin-left: 50px !important; /* Specific alignment for 50:50 layout */
            margin-right: auto !important;
            width: 470px !important;
            height: auto !important;
            object-fit: contain !important;
        }

        /* 2. SIDEBAR IMAGE */
        /* Targets images specifically inside the Sidebar */
        section[data-testid="stSidebar"] div[data-testid="stImage"] img {
            width: 250px !important; /* Smaller width for sidebar */
            margin-left: auto !important; /* Centered */
            margin-right: auto !important;
            display: block !important;
        }
        
        /* ============================================= */

        /* --- RIGHT PANEL: LOGIN FORM STYLE --- */
        [data-testid="stForm"] {
            background: linear-gradient(145deg, #1a1a1a, #252525);
            border-radius: 20px;
            padding: 40px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.5); /* Deep Shadow */
            border: 1px solid #333;
            text-align: center;
        }

        /* --- LEFT PANEL: GUIDE STYLE (Glassmorphism) --- */
        .guide-container {
            background: rgba(255, 255, 255, 0.05); /* Transparent White */
            backdrop-filter: blur(10px); /* Blur Effect */
            -webkit-backdrop-filter: blur(10px);
            border: 1px solid rgba(255, 255, 255, 0.1);
            border-left: 5px solid #00C9FF; /* Neon Blue Accent */
            border-radius: 20px;
            padding: 40px;
            margin-top: 10px;
            height: 100%;
            color: #e0e0e0;
        }
        
        .guide-header {
            color: #FFFFFF;
            font-size: 28px;
            font-weight: bold;
            margin-bottom: 25px;
            border-bottom: 1px solid rgba(255,255,255,0.1);
            padding-bottom: 15px;
        }

        .guide-step {
            margin-bottom: 25px;
            background: rgba(0,0,0,0.2);
            padding: 15px;
            border-radius: 10px;
            border-left: 3px solid #00C9FF;
        }
        
        .guide-step strong {
            color: #00C9FF; /* Green Highlight */
            font-size: 18px;
            display: block;
            margin-bottom: 5px;
        }

        /* --- BUTTON STYLING --- */
        div.stButton > button {
            width: 100%;
            border-radius: 12px;
            height: 3.5em;
            font-weight: bold;
            background: linear-gradient(90deg, #00FF99, #00C9FF);
            color: #000;
            border: none;
            transition: all 0.3s ease;
        }
        div.stButton > button:hover {
            transform: scale(1.02);
            box-shadow: 0 0 15px rgba(0, 255, 153, 0.4);
            color: black;
        }
        
        /* --- METRICS & ADVISOR --- */
        div[data-testid="stMetric"] {
            background: linear-gradient(145deg, #1a1a1a, #222);
            border: 1px solid #333;
            padding: 15px;
            border-radius: 15px;
            box-shadow: 0 4px 10px rgba(0,0,0,0.5);
        }
        .advisor-box { background: linear-gradient(45deg, #00C9FF, #92FE9D); color: #004d40; padding: 20px; border-radius: 15px; margin-bottom: 20px; font-weight: bold; }
        .danger-box { background: linear-gradient(45deg, #FF416C, #FF4B2B); color: white; padding: 20px; border-radius: 15px; margin-bottom: 20px; font-weight: bold; }
        .warn-box { background: linear-gradient(45deg, #FDC830, #F37335); color: black; padding: 20px; border-radius: 15px; margin-bottom: 20px; font-weight: bold; }
        .box-title { font-size: 22px; display: block; margin-bottom: 5px; text-transform: uppercase;}
        .tip-text { font-size: 16px; font-weight: normal; margin-top: 10px; border-top: 1px solid rgba(0,0,0,0.2); padding-top: 10px; }
    </style>
""", unsafe_allow_html=True)

# ==========================================
# 3. LOGIC FUNCTIONS
# ==========================================

def categorize_expense(description):
    desc = str(description).lower()
    categories = {
        'Housing': ['rent', 'emi', 'house', 'maintenance', 'property'],
        'Food': ['food', 'grocery', 'dine', 'pizza', 'burger', 'coffee', 'zomato', 'swiggy', 'restaurant'],
        'Transport': ['uber', 'ola', 'fuel', 'petrol', 'bus', 'train', 'flight', 'parking'],
        'Utilities': ['bill', 'electricity', 'water', 'gas', 'wifi', 'mobile', 'internet'],
        'Fun': ['movie', 'netflix', 'spotify', 'party', 'trip', 'game', 'subscription'],
        'Health': ['doctor', 'medicine', 'gym', 'health', 'hospital', 'pharmacy'],
        'Shopping': ['amazon', 'flipkart', 'cloth', 'shoe', 'myntra', 'zara', 'nike']
    }
    for category, keywords in categories.items():
        if any(word in desc for word in keywords): return category
    return 'Other'

def get_financial_advice(remaining, salary):
    percent_saved = (remaining / salary) * 100 if salary > 0 else 0
    tips_list = []
    
    if remaining < 0:
        title = "🚨 STOP SPENDING!"
        css_class = "danger-box"
        msg = "You spent more money than you earned! Do not use credit cards right now."
        tips_list = ["💡 Urgent: Freeze your credit cards immediately.", "💡 Action: Cancel unused subscriptions.", "💡 Action: Eat strictly at home.", "💡 Tip: Sell unused items."]
    elif percent_saved < 10:
        title = "⚠️ BE CAREFUL"
        css_class = "warn-box"
        msg = "You have very little money left. Try to cook at home instead of ordering food."
        tips_list = ["💡 Strategy: Use the 24-Hour Rule.", "💡 Tip: Buy generic brands.", "💡 Action: Check for hidden fees.", "💡 Goal: Save ₹50/day."]
    elif percent_saved < 30:
        title = "✅ DOING GOOD"
        css_class = "advisor-box"
        msg = "You are saving money! Keep it up. Maybe put some in a savings account?"
        tips_list = ["💡 Smart Move: Build an Emergency Fund.", "💡 Investment: Start a small SIP.", "💡 Strategy: 50-30-20 Rule.", "💡 Tip: Look for tax-saving options."]
    else:
        title = "🚀 EXCELLENT WORK"
        css_class = "advisor-box"
        msg = "You are a money master! You saved a lot. You should invest this extra cash."
        tips_list = ["💡 Pro Tip: Don't keep idle cash.", "💡 Wealth: Diversify investments.", "💡 Growth: Increase SIP annually.", "💡 Future: Plan for retirement."]
    
    selected_tip = random.choice(tips_list)
    return title, css_class, msg, selected_tip

def show_guide_content():
    st.markdown("""
    ### **Quick Guide**
    1. **Set Salary:** Use the sidebar input.
    2. **Add Data:** Type expenses or upload Excel.
    3. **Check Charts:** See where your money goes.
    """)

# ==========================================
# 4. APP FLOW CONTROL
# ==========================================

# --- STATE 1: LOGIN SCREEN (50:50 SPLIT) ---
if st.session_state.app_mode == 'login':
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # 50:50 Ratio
    col_left, col_right = st.columns(2, gap="large")

    # --- LEFT PANEL: GUIDE ---
    with col_left:
        # NO indentation inside the HTML string to prevent Code Block rendering
        st.markdown("""
<div class="guide-container">
<div class="guide-header">📘 How It Works</div>
<div class="guide-step">
<strong>1. Set Profile</strong>
Go to the sidebar and enter your <b>Monthly Salary</b> and set your <b>Budget Limits</b> for food, travel, etc.
</div>
<div class="guide-step">
<strong>2. Add Expenses</strong>
You can either <b>Type Manually</b> in the table or <b>Upload an Excel</b> file with your transaction history.
</div>
<div class="guide-step">
<strong>3. Get Insights</strong>
Watch the dashboard automatically calculate your savings and give you <b>AI-powered advice</b> on how to save more.
</div>
<p style="margin-top: 30px; font-size: 14px; opacity: 0.7; text-align: center;">
<i>"Financial freedom starts with understanding where your money goes."</i>
</p>
</div>
""", unsafe_allow_html=True)

    # --- RIGHT PANEL: LOGIN FORM ---
    with col_right:
        # Spacer
        st.markdown("<br>", unsafe_allow_html=True)
        
        # Image
        try:
            st.image("spendsense3.png") 
        except:
            st.markdown("<h1 style='text-align: center; color: #00FF99;'>✨ SpendSense</h1>", unsafe_allow_html=True)
        
        st.markdown("<h4 style='text-align: center; color: #FFFFFF; margin-bottom: 30px;'>Your Personal Finance AI</h4>", unsafe_allow_html=True)
        
        # Login Form
        with st.form("login_form"):
            st.markdown("<h5 style='color: white;'>Who are we analyzing?</h5>", unsafe_allow_html=True)
            name_input = st.text_input("", placeholder="e.g. Rahul, Priya...")
            
            st.markdown("<br>", unsafe_allow_html=True) 
            
            submitted = st.form_submit_button("🚀 Start My Journey")
            
            if submitted:
                if name_input.strip() != "":
                    st.session_state.user_name = name_input
                    st.session_state.app_mode = 'popup'
                    st.rerun()
                else:
                    st.warning("Please enter your name first!")

# --- STATE 2: POPUP WARNING ---
elif st.session_state.app_mode == 'popup':
    
    st.markdown("<br><br>", unsafe_allow_html=True)
    c1, c2, c3 = st.columns([1, 1.5, 1])
    
    with c2:
        st.markdown("""
            <div style="
                background: linear-gradient(145deg, #1E1E1E, #252525);
                border: 2px solid #FFDD00;
                border-radius: 20px;
                padding: 40px;
                text-align: center;
                box-shadow: 0 0 30px rgba(255, 221, 0, 0.15);
                position: relative;
            ">
                <div style="font-size: 60px; margin-bottom: 10px;">⚠️</div>
                <h2 style="color: #FFDD00; margin: 0 0 15px 0;">Important Privacy Notice</h2>
                <p style="font-size: 18px; color: #e0e0e0; line-height: 1.6;">
                    This app runs entirely in your browser's <b>temporary memory</b>.
                </p>
                <p style="font-size: 16px; color: #aaaaaa; margin-bottom: 0;">
                    <b>No data is saved.</b><br>
                    If you refresh the page or close the tab, your data will be deleted immediately.
                </p>
            </div>
        """, unsafe_allow_html=True)
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        if st.button("✅ I Understand, Let's Start", type="primary", use_container_width=True):
            st.session_state.app_mode = 'dashboard'
            st.rerun()

# --- STATE 3: MAIN DASHBOARD ---
elif st.session_state.app_mode == 'dashboard':
    
    with st.sidebar:
        try:
            st.image("spendsense2.png", use_container_width=True)
        except:
            st.markdown("## ✨ SpendSense")
        with st.expander("📘 Quick Guide"):
            show_guide_content()
        if st.session_state.salary == 0:
            st.info("👇 **Enter this first!**")
        st.number_input("💵 Monthly Salary (₹)", min_value=0, step=1000, key='salary', help="Type your salary and press Enter OR click anywhere outside the box.")

    st.title(f"👋 Hello, {st.session_state.user_name}!")
    
    if st.session_state.salary == 0:
        st.warning("⬅️ **Action Required!**")
        st.info("Please go to the **Left Sidebar** and enter your **Monthly Salary** to unlock the dashboard.")
        st.stop()
    
    st.subheader("🎯 Set Monthly Expense Limits ")
    st.caption("Adjust these sliders to set goals for your spending. Leave at 0 if you don't want to track limits.")
    
    b1, b2 = st.columns(2)
    with b1:
        st.slider("🍔 Food Limit", 0, 20000, step=500, key='bud_food')
        st.slider("🚗 Travel Limit", 0, 10000, step=500, key='bud_trans')
    with b2:
        st.slider("🎉 Fun Limit", 0, 10000, step=500, key='bud_fun')
        st.slider("💡 Bills Limit", 0, 10000, step=500, key='bud_util')

    st.markdown("---")
    st.subheader("📝 Add Your Expenses")
    input_method = st.radio("Choose Input Method:", ["📂 Upload Excel File", "✍️ Type It Myself"], horizontal=True)
    df = None 

    if input_method == "📂 Upload Excel File":
        uploaded_file = st.file_uploader("Drop your Excel file here", type=["xlsx"])
        if uploaded_file:
            try:
                df = pd.read_excel(uploaded_file)
            except:
                st.error("Oops! That file didn't work.")
    else:
        st.caption("👇 Click on the table below to add items.")
        if 'manual_data' not in st.session_state:
            st.session_state.manual_data = pd.DataFrame({"Description": pd.Series(dtype='str'), "Amount": pd.Series(dtype='int')})
        edited_df = st.data_editor(
            st.session_state.manual_data, 
            num_rows="dynamic", 
            use_container_width=True,
            column_config={
                "Description": st.column_config.TextColumn("Description", help="Type Item Name (e.g. Pizza, Fuel)"),
                "Amount": st.column_config.NumberColumn("Amount (₹)", min_value=0, help="Type Cost (e.g. 500)")
            }
        )
        if not edited_df.empty: df = edited_df

    if df is not None and not df.empty:
        if df.dropna(how='all').empty:
            st.caption("Waiting for data...")
        elif 'Description' in df.columns and 'Amount' in df.columns:
            df['Category'] = df['Description'].apply(categorize_expense)
            total_spent = df['Amount'].sum()
            remaining_salary = st.session_state.salary - total_spent
            
            st.markdown("---")
            st.subheader("💰 Money Overview")
            c1, c2, c3 = st.columns(3)
            c1.metric("Money In (Salary)", f"₹{st.session_state.salary:,.0f}")
            c2.metric("Money Out (Spent)", f"₹{total_spent:,.0f}", delta="Total Cost", delta_color="inverse")
            c3.metric("Money Left (Savings)", f"₹{remaining_salary:,.0f}", delta="In Your Pocket", delta_color="normal")
            
            st.markdown("<br>", unsafe_allow_html=True)
            title, css_class, message, tip = get_financial_advice(remaining_salary, st.session_state.salary)
            st.markdown(f"""<div class="{css_class}"><span class="box-title">{title}</span>{message}<div class="tip-text">{tip}</div></div>""", unsafe_allow_html=True)

            total_budget_set = st.session_state.bud_food + st.session_state.bud_trans + st.session_state.bud_fun + st.session_state.bud_util
            
            if total_budget_set > 0:
                st.subheader("🎯 Budget Check")
                s_food = df[df['Category'] == 'Food']['Amount'].sum()
                s_trans = df[df['Category'] == 'Transport']['Amount'].sum()
                s_fun = df[df['Category'] == 'Fun']['Amount'].sum()
                s_util = df[df['Category'] == 'Utilities']['Amount'].sum()
                col1, col2, col3, col4 = st.columns(4)
                def smart_metric(col, label, spent, budget):
                    if budget > 0:
                        remaining = budget - spent
                        col.metric(label, f"₹{spent:,.0f}", f"{remaining:,.0f} Left", delta_color="normal")
                    else:
                        col.metric(label, f"₹{spent:,.0f}", "No Limit Set", delta_color="off")
                smart_metric(col1, "Food", s_food, st.session_state.bud_food)
                smart_metric(col2, "Travel", s_trans, st.session_state.bud_trans)
                smart_metric(col3, "Fun Stuff", s_fun, st.session_state.bud_fun)
                smart_metric(col4, "Bills", s_util, st.session_state.bud_util)

            st.markdown("---")
            st.subheader("🔎 Quick Analysis")
            if total_spent > 0:
                highest_cat = df.groupby('Category')['Amount'].sum().idxmax()
                highest_amount = df.groupby('Category')['Amount'].sum().max()
                avg_expense = df['Amount'].mean()
                total_transactions = len(df)
                a1, a2, a3, a4 = st.columns(4)
                a1.metric("Most Spent On", highest_cat)
                a2.metric("Highest Value", f"₹{highest_amount:,.0f}")
                a3.metric("Avg Transaction", f"₹{avg_expense:,.0f}")
                a4.metric("Total Items", total_transactions)
                st.markdown("---")
                st.subheader("📊 Category Breakdown")
                fig_pie = px.pie(df, values='Amount', names='Category', hole=0.6, color_discrete_sequence=['#FF0099', '#00FF99', '#00CCFF', '#FFDD00', '#9900FF'])
                fig_pie.update_traces(textinfo='percent+label', textposition='outside')
                st.plotly_chart(fig_pie, use_container_width=True)
                if total_budget_set > 0:
                    st.subheader("📉 Plan vs. Reality")
                    cats = ['Food', 'Travel', 'Fun', 'Bills']
                    acts = [df[df['Category'] == 'Food']['Amount'].sum(), df[df['Category'] == 'Transport']['Amount'].sum(), df[df['Category'] == 'Fun']['Amount'].sum(), df[df['Category'] == 'Utilities']['Amount'].sum()]
                    buds = [st.session_state.bud_food, st.session_state.bud_trans, st.session_state.bud_fun, st.session_state.bud_util]
                    fig_bar = go.Figure()
                    fig_bar.add_trace(go.Bar(name='Your Limit', x=cats, y=buds, marker_color='#444'))
                    fig_bar.add_trace(go.Bar(name='You Spent', x=cats, y=acts, marker_color='#FF4B2B')) 
                    fig_bar.update_layout(barmode='group', paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
                    st.plotly_chart(fig_bar, use_container_width=True)
            else:
                st.info("Start adding expenses to see the charts!")
        else:
            st.error("❌ Error: Use columns 'Description' and 'Amount'.")
    elif input_method == "📂 Upload Excel File" and not df:
        st.info("👆 Please upload a file to start.")

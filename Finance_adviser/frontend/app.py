import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import date, timedelta
import os

from api_client import APIClient

# Page configuration
st.set_page_config(
    page_title="AI Financial Guardian",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Set styling options for plots
sns.set_theme(style="darkgrid")
plt.rcParams.update({
    'grid.color': 'rgba(255, 255, 255, 0.1)',
    'text.color': '#f3f4f6',
    'axes.labelcolor': '#9ca3af',
    'xtick.color': '#9ca3af',
    'ytick.color': '#9ca3af',
    'figure.facecolor': '#111827',
    'axes.facecolor': '#1e293b'
})

# Helper to load and inject CSS
def local_css(file_name):
    if os.path.exists(file_name):
        with open(file_name) as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

local_css("frontend/styles.css")
local_css("styles.css")  # safety check

# Header Logo area
st.markdown("""
<div class='glass-card' style='text-align: center; padding: 20px; background: linear-gradient(135deg, rgba(30, 41, 59, 0.9) 0%, rgba(15, 23, 42, 0.95) 100%); margin-bottom: 25px;'>
    <h1 class='header-gradient' style='font-size: 2.8rem; margin: 0;'>🛡️ AI Financial Guardian</h1>
    <p class='subtitle-text' style='margin: 8px 0 0 0;'>Smart Budgeting, Saving & Purchase Advisor powered by Explainable AI</p>
</div>
""", unsafe_allow_html=True)

# Verify API connection, show error if backend is down
try:
    budget_data = APIClient.get_budget()
    categories_list = APIClient.get_categories()
    backend_live = True
except Exception as e:
    backend_live = False
    st.error("⚠️ Connection Error: Unable to connect to the FastAPI backend. Please run 'python run.py' to launch both servers.")
    st.info("Retrying connection in the background...")
    st.stop()

# Sidebar Navigation
st.sidebar.markdown("""
<div style='text-align: center; padding-bottom: 10px;'>
    <h3 style='color: #6366f1; font-weight: 700; margin-bottom: 5px;'>🛡️ Guardian Hub</h3>
</div>
""", unsafe_allow_html=True)

menu = st.sidebar.radio(
    "NAVIGATION",
    [
        "📊 Executive Dashboard",
        "💰 Salary & Budget Planner",
        "📁 Custom Categories",
        "💸 Expense Recorder & Logs",
        "🧠 AI Insights & Optimizer",
        "🛒 Smart Purchase Advisor"
    ]
)

# Quick stats in sidebar
st.sidebar.markdown("---")
st.sidebar.subheader("🔒 Security & Status")
st.sidebar.success("● API Server: Online (SQLite Connected)")
st.sidebar.caption("Financial details are stored locally and fully secure.")

# Prepare categories helper lists
category_names = [c["name"] for c in categories_list]
category_types = {c["name"]: c["type"] for c in categories_list}

# ==========================================
# 1. EXECUTIVE DASHBOARD PAGE
# ==========================================
if menu == "📊 Executive Dashboard":
    st.subheader("📊 Executive Financial Health Dashboard")
    
    # Load data from api
    try:
        overview = APIClient.get_insights_overview()
    except Exception:
        st.warning("Failed to fetch fresh dashboard data. Please try recording an expense to generate history.")
        st.stop()
        
    col1, col2 = st.columns([1, 2])
    
    with col1:
        # Financial Health Score Card
        score = overview["health_score"]
        if score >= 80:
            score_color = "success"
            score_text = "EXCELLENT"
            score_pill = "#10b981"
        elif score >= 50:
            score_color = "warning"
            score_text = "FAIR"
            score_pill = "#f59e0b"
        else:
            score_color = "danger"
            score_text = "NEEDS ATTENTION"
            score_pill = "#ef4444"
            
        st.markdown(f"""
        <div class='glass-card' style='text-align: center;'>
            <h3 style='margin-top: 0; color: #9ca3af;'>Financial Health Score</h3>
            <div style='display: inline-block; width: 140px; height: 140px; border-radius: 50%; border: 8px solid {score_pill}; line-height: 124px; font-size: 2.5rem; font-weight: 800; color: {score_pill}; margin: 15px 0;'>
                {score}
            </div>
            <h4 class='glow-text-{score_color}' style='margin: 0;'>{score_text}</h4>
            <p style='font-size: 0.85rem; color: #9ca3af; margin-top: 8px;'>Based on budget capping adherence, actual savings rate, and waste control.</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Key alerts lists
        st.markdown("<h4 style='color: #a5b4fc; font-weight: 600; margin-top: 15px;'>🔔 Active AI Guardian Alerts</h4>", unsafe_allow_html=True)
        if not overview["alerts"]:
            st.markdown("<div class='alert-banner info'>✅ Your finances look secure. No budget overruns or impulse flags detected!</div>", unsafe_allow_html=True)
        else:
            for alert in overview["alerts"]:
                if "Urgent" in alert or "Overspending" in alert:
                    st.markdown(f"<div class='alert-banner danger'>🚨 {alert}</div>", unsafe_allow_html=True)
                elif "Impulse" in alert or "Waste" in alert:
                    st.markdown(f"<div class='alert-banner warning'>⚠️ {alert}</div>", unsafe_allow_html=True)
                else:
                    st.markdown(f"<div class='alert-banner info'>💡 {alert}</div>", unsafe_allow_html=True)

    with col2:
        # Statistics Summary Metrics
        st.markdown("<h4 style='color: #a5b4fc; font-weight: 600; margin-top: 0;'>💵 Monthly Overview (Current Month)</h4>", unsafe_allow_html=True)
        
        m1, m2, m3 = st.columns(3)
        with m1:
            st.markdown(f"""
            <div class='metric-container danger'>
                <div>
                    <div style='font-size: 0.8rem; color: #9ca3af;'>TOTAL SPENT</div>
                    <div style='font-size: 1.6rem; font-weight: 700; color: #fee2e2;'>₹{overview["total_spent"]:,.2f}</div>
                </div>
            </div>
            """, unsafe_allow_html=True)
        with m2:
            st.markdown(f"""
            <div class='metric-container success'>
                <div>
                    <div style='font-size: 0.8rem; color: #9ca3af;'>REMAINING INCOME</div>
                    <div style='font-size: 1.6rem; font-weight: 700; color: #d1fae5;'>₹{overview["remaining_budget"]:,.2f}</div>
                </div>
            </div>
            """, unsafe_allow_html=True)
        with m3:
            st.markdown(f"""
            <div class='metric-container warning'>
                <div>
                    <div style='font-size: 0.8rem; color: #9ca3af;'>TARGET SAVINGS</div>
                    <div style='font-size: 1.6rem; font-weight: 700; color: #fef3c7;'>₹{overview["savings_limit"]:,.2f}</div>
                </div>
            </div>
            """, unsafe_allow_html=True)
            
        # Group Limit Progress Bars (50/30/20 rules)
        st.markdown("<h4 style='color: #a5b4fc; font-weight: 600; margin-top: 15px;'>🛡️ 50/30/20 Rule Budget Capping</h4>", unsafe_allow_html=True)
        
        # Needs
        needs_pct = min(100.0, (overview["needs_spent"] / overview["needs_limit"] * 100)) if overview["needs_limit"] > 0 else 0
        needs_color = "#10b981" if needs_pct <= 90 else "#ef4444"
        st.markdown(f"""
        <div class='glass-card' style='padding: 15px; margin-bottom: 12px;'>
            <div style='display: flex; justify-content: space-between; font-size: 0.9rem;'>
                <span style='font-weight: 600;'>🟢 Needs (Groceries, Petrol, Medical, Service)</span>
                <span>₹{overview["needs_spent"]:,.2f} / ₹{overview["needs_limit"]:,.2f} (<b>{needs_pct:.1f}%</b>)</span>
            </div>
            <div class='progress-bar-container'>
                <div class='progress-bar-fill' style='width: {needs_pct}%; background-color: {needs_color};'></div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # Wants
        wants_pct = min(100.0, (overview["wants_spent"] / overview["wants_limit"] * 100)) if overview["wants_limit"] > 0 else 0
        wants_color = "#f59e0b" if wants_pct <= 90 else "#ef4444"
        st.markdown(f"""
        <div class='glass-card' style='padding: 15px; margin-bottom: 12px;'>
            <div style='display: flex; justify-content: space-between; font-size: 0.9rem;'>
                <span style='font-weight: 600;'>🟡 Wants (Shopping, Picnic, Subscriptions)</span>
                <span>₹{overview["wants_spent"]:,.2f} / ₹{overview["wants_limit"]:,.2f} (<b>{wants_pct:.1f}%</b>)</span>
            </div>
            <div class='progress-bar-container'>
                <div class='progress-bar-fill' style='width: {wants_pct}%; background-color: {wants_color};'></div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # Savings
        # For savings, actual saved is savings_saved + actual_savings (remaining income)
        total_saved_actual = overview["savings_saved"] + overview["remaining_budget"]
        savings_pct = min(100.0, (total_saved_actual / overview["savings_limit"] * 100)) if overview["savings_limit"] > 0 else 0
        savings_color = "#10b981" if savings_pct >= 90 else "#f59e0b"
        st.markdown(f"""
        <div class='glass-card' style='padding: 15px; margin-bottom: 15px;'>
            <div style='display: flex; justify-content: space-between; font-size: 0.9rem;'>
                <span style='font-weight: 600;'>🔵 Savings (Investments, Emergency fund)</span>
                <span>₹{total_saved_actual:,.2f} / ₹{overview["savings_limit"]:,.2f} (<b>{savings_pct:.1f}%</b>)</span>
            </div>
            <div class='progress-bar-container'>
                <div class='progress-bar-fill' style='width: {savings_pct}%; background-color: {savings_color};'></div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")
    
    # 2. Charts section
    st.subheader("📈 Spending Analytics & Distributions")
    colChart1, colChart2 = st.columns(2)
    
    # Query last 60 expenses for rich charts
    expenses_data = APIClient.get_expenses(limit=200)
    df_exp = pd.DataFrame(expenses_data["data"])
    
    if df_exp.empty:
        st.info("No transaction history available to plot charts. Seed the database or log an expense.")
    else:
        df_exp['date'] = pd.to_datetime(df_exp['date'])
        df_exp['amount'] = df_exp['amount'].astype(float)
        
        with colChart1:
            st.markdown("<h5 style='text-align: center; color: #a5b4fc;'>Category-Wise Spending Breakdown</h5>", unsafe_allow_html=True)
            cat_totals = df_exp.groupby('category_name')['amount'].sum().reset_index()
            
            fig, ax = plt.subplots(figsize=(6, 5))
            colors = sns.color_palette("husl", len(cat_totals))
            wedges, texts, autotexts = ax.pie(
                cat_totals['amount'],
                labels=cat_totals['category_name'],
                autopct='%1.1f%%',
                startangle=140,
                colors=colors,
                textprops=dict(color="w"),
                wedgeprops=dict(width=0.4, edgecolor='none') # Donut chart style
            )
            for autotext in autotexts:
                autotext.set_color('white')
                autotext.set_weight('bold')
                
            fig.patch.set_facecolor('#111827')
            ax.set_facecolor('#111827')
            st.pyplot(fig)
            
        with colChart2:
            st.markdown("<h5 style='text-align: center; color: #a5b4fc;'>Daily Spending Fluctuations (Last 30 Days)</h5>", unsafe_allow_html=True)
            
            # Group by date for last 30 days
            thirty_days_ago = pd.to_datetime(date.today() - timedelta(days=30))
            df_30 = df_exp[df_exp['date'] >= thirty_days_ago]
            
            if df_30.empty:
                st.write("Insufficient data for the last 30 days trend.")
            else:
                daily_spent = df_30.groupby('date')['amount'].sum().reset_index()
                daily_spent = daily_spent.sort_values('date')
                
                fig, ax = plt.subplots(figsize=(7, 5.2))
                ax.plot(daily_spent['date'], daily_spent['amount'], marker='o', linewidth=2.5, color='#6366f1', label='Daily Expense')
                ax.fill_between(daily_spent['date'], daily_spent['amount'], alpha=0.15, color='#6366f1')
                
                ax.set_xlabel("Date", fontsize=10)
                ax.set_ylabel("Spent Amount (₹)", fontsize=10)
                plt.xticks(rotation=45)
                fig.patch.set_facecolor('#111827')
                ax.set_facecolor('#1e293b')
                st.pyplot(fig)

# ==========================================
# 2. SALARY & BUDGET PLANNER
# ==========================================
elif menu == "💰 Salary & Budget Planner":
    st.subheader("💰 Monthly Salary-Based Budget Configuration")
    
    st.write(
        "Here you can adjust your primary monthly income and dynamically divide it into Needs, Wants, and Savings using "
        "adjustable sliders. You can further manage individual limits for each sub-category."
    )
    
    # Form to submit budget updates
    with st.form("budget_form"):
        st.markdown("<h4 style='color: #6366f1;'>1. Master 50/30/20 Budget Capping Rule</h4>", unsafe_allow_html=True)
        
        salary_input = st.number_input("Monthly Income / Salary (₹)", value=float(budget_data["monthly_salary"]), min_value=1000.0, step=1000.0)
        
        st.write("Adjust allocation percentages. Ensure they sum to exactly 100%:")
        c1, c2, c3 = st.columns(3)
        with c1:
            needs_val = st.slider("Needs (%)", 0, 100, int(budget_data["needs_pct"]))
        with c2:
            wants_val = st.slider("Wants (%)", 0, 100, int(budget_data["wants_pct"]))
        with c3:
            savings_val = st.slider("Savings (%)", 0, 100, int(budget_data["savings_pct"]))
            
        sum_pct = needs_val + wants_val + savings_val
        
        if sum_pct != 100:
            st.error(f"❌ Error: Allocation sum is **{sum_pct}%**. It must sum to exactly **100%**.")
        else:
            st.success(f"✓ Valid breakdown: Needs ₹{salary_input * (needs_val/100):,.2f} | Wants ₹{salary_input * (wants_val/100):,.2f} | Savings ₹{salary_input * (savings_val/100):,.2f}")
            
        save_budget = st.form_submit_button("Save Master Rules")
        if save_budget:
            if sum_pct == 100:
                APIClient.update_budget(salary_input, float(needs_val), float(wants_val), float(savings_val))
                st.success("✓ Master budget configuration updated successfully! Refreshing dashboard...")
                st.rerun()
                
    st.markdown("---")
    
    # Category limits
    st.markdown("<h4 style='color: #6366f1;'>2. Sub-Category Budget Capping (Adaptive Limits)</h4>", unsafe_allow_html=True)
    st.write("Tune individual bounds for your active categories. This helps the AI detect category overrun warnings.")
    
    # Display and edit category limits
    # Group categories by type
    cats_grouped = {"Needs": [], "Wants": [], "Savings": []}
    for c in categories_list:
        cats_grouped[c["type"]].append(c)
        
    t1, t2, t3 = st.tabs(["🟢 Needs Categories", "🟡 Wants Categories", "🔵 Savings Categories"])
    
    with t1:
        st.write("Allocated Group Limit: **₹{:,.2f}**".format(float(budget_data["monthly_salary"]) * (float(budget_data["needs_pct"])/100)))
        with st.form("needs_limits_form"):
            new_limits = {}
            for c in cats_grouped["Needs"]:
                new_limits[c["name"]] = st.number_input(f"{c['name']} Limit (₹)", value=float(c["budget_limit"]), min_value=0.0, step=100.0)
            
            submit_needs = st.form_submit_button("Save Needs Bounds")
            if submit_needs:
                for cat_name, lim in new_limits.items():
                    APIClient.update_category(cat_name, "Needs", lim)
                st.success("✓ Needs sub-limits updated successfully!")
                st.rerun()
                
    with t2:
        st.write("Allocated Group Limit: **₹{:,.2f}**".format(float(budget_data["monthly_salary"]) * (float(budget_data["wants_pct"])/100)))
        with st.form("wants_limits_form"):
            new_limits = {}
            for c in cats_grouped["Wants"]:
                new_limits[c["name"]] = st.number_input(f"{c['name']} Limit (₹)", value=float(c["budget_limit"]), min_value=0.0, step=100.0)
            
            submit_wants = st.form_submit_button("Save Wants Bounds")
            if submit_wants:
                for cat_name, lim in new_limits.items():
                    APIClient.update_category(cat_name, "Wants", lim)
                st.success("✓ Wants sub-limits updated successfully!")
                st.rerun()
                
    with t3:
        st.write("Allocated Group Limit: **₹{:,.2f}**".format(float(budget_data["monthly_salary"]) * (float(budget_data["savings_pct"])/100)))
        with st.form("savings_limits_form"):
            new_limits = {}
            for c in cats_grouped["Savings"]:
                new_limits[c["name"]] = st.number_input(f"{c['name']} Limit (₹)", value=float(c["budget_limit"]), min_value=0.0, step=100.0)
            
            submit_savings = st.form_submit_button("Save Savings Bounds")
            if submit_savings:
                for cat_name, lim in new_limits.items():
                    APIClient.update_category(cat_name, "Savings", lim)
                st.success("✓ Savings sub-limits updated successfully!")
                st.rerun()

# ==========================================
# 3. CUSTOM CATEGORIES
# ==========================================
elif menu == "📁 Custom Categories":
    st.subheader("📁 Custom Category Management")
    st.write("Personalize your budget! Add, edit, or remove custom expense labels tailored to your life.")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("<h4 style='color: #6366f1;'>Add Custom Category</h4>", unsafe_allow_html=True)
        with st.form("add_cat_form"):
            cat_name_in = st.text_input("Category Name (e.g., Gym, Picnic, Travel)")
            cat_type_in = st.selectbox("Allocation Type", ["Needs", "Wants", "Savings"])
            cat_limit_in = st.number_input("Monthly Capped Budget Limit (₹)", value=1000.0, min_value=0.0, step=100.0)
            
            submit_cat = st.form_submit_button("Create Category")
            if submit_cat:
                if not cat_name_in.strip():
                    st.error("❌ Category name cannot be empty")
                else:
                    try:
                        APIClient.add_category(cat_name_in.strip(), cat_type_in, cat_limit_in)
                        st.success(f"✓ Custom category '{cat_name_in.strip()}' created!")
                        st.rerun()
                    except Exception as e:
                        st.error(f"❌ Error adding category: {e}")
                        
        # Delete Custom Category Section
        st.markdown("<h4 style='color: #ef4444;'>Remove Custom Category</h4>", unsafe_allow_html=True)
        custom_cats_exist = [c for c in categories_list if c["is_custom"]]
        
        if not custom_cats_exist:
            st.info("No custom categories added yet. Default system categories cannot be deleted to ensure system integrity.")
        else:
            with st.form("delete_cat_form"):
                delete_cat_name = st.selectbox("Select Custom Category to Remove", [c["name"] for c in custom_cats_exist])
                confirm_del = st.form_submit_button("Delete Category", type="primary")
                
                if confirm_del:
                    try:
                        APIClient.delete_category(delete_cat_name)
                        st.success(f"✓ Custom category '{delete_cat_name}' removed!")
                        st.rerun()
                    except Exception as e:
                        st.error(f"❌ Error deleting category: {e}")

    with col2:
        st.markdown("<h4 style='color: #a5b4fc;'>Active Expense Categories Registry</h4>", unsafe_allow_html=True)
        
        # Display as a table
        df_cats = pd.DataFrame(categories_list)
        df_cats.columns = ["ID", "Category Name", "Type", "Custom Category?", "Budget Limit (₹)"]
        df_cats = df_cats.drop(columns=["ID"])
        st.dataframe(df_cats, use_container_width=True)

# ==========================================
# 4. EXPENSE RECORDER & TABULAR LOGS
# ==========================================
elif menu == "💸 Expense Recorder & Logs":
    st.subheader("💸 Record Daily Spending & Tabular Transaction Logs")
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.markdown("<h4 style='color: #6366f1;'>Record New Expense</h4>", unsafe_allow_html=True)
        st.caption("AI will automatically classify the category as Need, Want, or Waste using our ML classifier.")
        
        with st.form("add_expense_form"):
            exp_title = st.text_input("Expense Title (e.g., Apple Store, Shell Petrol, Swiggy Dinner)")
            exp_amt = st.number_input("Spent Amount (₹)", value=100.0, min_value=1.0, step=50.0)
            exp_cat = st.selectbox("Category Name", category_names)
            exp_date = st.date_input("Transaction Date", date.today())
            exp_desc = st.text_area("Optional Description", "")
            
            # Optional overrides
            exp_override = st.selectbox("Manual ML Override Label (Leave default to let AI classify)", ["Let AI Classify", "Need", "Want", "Waste"])
            
            submit_exp = st.form_submit_button("Record Transaction")
            
            if submit_exp:
                if not exp_title.strip():
                    st.error("❌ Expense Title is required")
                else:
                    classification = None if exp_override == "Let AI Classify" else exp_override
                    try:
                        res = APIClient.add_expense(
                            title=exp_title.strip(),
                            amount=exp_amt,
                            category_name=exp_cat,
                            expense_date=exp_date,
                            classification=classification,
                            description=exp_desc.strip() if exp_desc.strip() else None
                        )
                        st.success(f"✓ Recorded: '{exp_title.strip()}' for ₹{exp_amt:,.2f}! Classified as: **{res['classification']}**")
                        st.rerun()
                    except Exception as e:
                        st.error(f"❌ Error adding expense: {e}")
                        
        # Interactive AI Classifier Feedback loop
        st.markdown("<h4 style='color: #a5b4fc;'>🧠 Corrective Feedback Loop</h4>", unsafe_allow_html=True)
        st.caption("Correct an expense classification below to teach the Scikit-Learn classifier your personal preferences.")
        
        # Load last 10 expenses for quick correction selection
        try:
            recent_exp = APIClient.get_expenses(limit=15)["data"]
            if recent_exp:
                with st.form("correct_class_form"):
                    selected_exp_label = st.selectbox(
                        "Select Recent Transaction",
                        [f"#{e['id']}: {e['title']} - ₹{e['amount']:,.1f} (Currently: {e['classification']})" for e in recent_exp]
                    )
                    correct_lbl = st.selectbox("Correct Label", ["Need", "Want", "Waste"])
                    submit_correct = st.form_submit_button("Re-classify & Train AI")
                    
                    if submit_correct:
                        exp_id = int(selected_exp_label.split(":")[0].replace("#", ""))
                        try:
                            APIClient.update_expense(exp_id, classification=correct_lbl)
                            st.success(f"✓ Reclassified transaction #{exp_id} to '{correct_lbl}' and retrained ML pipeline!")
                            st.rerun()
                        except Exception as ex:
                            st.error(f"Failed: {ex}")
            else:
                st.info("No logs registered yet.")
        except Exception:
            pass

    with col2:
        st.markdown("<h4 style='color: #a5b4fc;'>🔍 Historical Transaction Log</h4>", unsafe_allow_html=True)
        
        # Filtering parameters
        cFilters1, cFilters2, cFilters3 = st.columns(3)
        with cFilters1:
            filter_cat = st.selectbox("Filter Category", ["All"] + category_names)
        with cFilters2:
            filter_cls = st.selectbox("Filter Classification", ["All", "Need", "Want", "Waste"])
        with cFilters3:
            filter_search = st.text_input("Search Title Keyword", "")
            
        # Date range filtering
        st.caption("Custom Date Range filter:")
        cDates1, cDates2 = st.columns(2)
        with cDates1:
            start_date_f = st.date_input("From Date", date.today() - timedelta(days=60))
        with cDates2:
            end_date_f = st.date_input("To Date", date.today())
            
        # Pagination settings
        page_size = 20
        # Fetch expenses
        selected_cat = None if filter_cat == "All" else filter_cat
        selected_cls = None if filter_cls == "All" else filter_cls
        
        # Pull logs
        try:
            raw_expenses_res = APIClient.get_expenses(
                skip=0,
                limit=500,
                category=selected_cat,
                classification=selected_cls,
                start_date=start_date_f,
                end_date=end_date_f
            )
            df_full = pd.DataFrame(raw_expenses_res["data"])
            
            if df_full.empty:
                st.info("No transaction records found matching active filter bounds.")
            else:
                # Apply title search locally
                if filter_search.strip():
                    df_full = df_full[df_full['title'].str.contains(filter_search, case=False, na=False)]
                
                # Format dataframe
                df_disp = df_full.copy()
                df_disp.columns = ["ID", "Title", "Amount (₹)", "Category", "Date", "Classification", "Description"]
                
                # Display total count
                st.write(f"Showing **{len(df_disp)}** matching transactions.")
                st.dataframe(df_disp, use_container_width=True, hide_index=True)
                
                # Option to delete selected transactions
                st.markdown("<h5 style='color: #ef4444;'>🗑️ Delete Transaction Log</h5>", unsafe_allow_html=True)
                with st.form("delete_exp_form"):
                    del_id = st.number_input("Enter Transaction ID to permanently delete", min_value=1, step=1)
                    submit_del = st.form_submit_button("Delete Record", type="primary")
                    if submit_del:
                        try:
                            APIClient.delete_expense(del_id)
                            st.success(f"✓ Transaction record #{del_id} deleted successfully!")
                            st.rerun()
                        except Exception as e:
                            st.error(f"Error: {e}. Record ID may not exist.")
        except Exception as e:
            st.error(f"Error fetching logs: {e}")

# ==========================================
# 5. AI INSIGHTS & OPTIMIZER SIMULATOR
# ==========================================
elif menu == "🧠 AI Insights & Optimizer":
    st.subheader("🧠 AI-Driven Waste Minimization & Savings Optimizer")
    st.write(
        "AI Financial Guardian automatically isolates category wastes and helps reallocate discretionary leakages. "
        "Use this simulator to visual the yearly impact of trimming budgets."
    )
    
    # Fetch optimization suggestions
    try:
        opt_data = APIClient.get_insights_optimizer()
        targets = opt_data["optimization_targets"]
    except Exception:
        st.warning("Failed to calculate optimizations. Seed transaction data to activate models.")
        st.stop()
        
    if not targets:
        st.success("🎉 Outstanding discipline! No leakage or unnecessary Waste categories detected this month.")
    else:
        st.markdown("<h4 style='color: #6366f1;'>1. Active Leakage & Waste Detections</h4>", unsafe_allow_html=True)
        
        # Display recommendations in beautiful card boxes
        for t in targets:
            color_border = "rgba(239, 68, 68, 0.3)" if t["waste_spent"] > 0 else "rgba(245, 158, 11, 0.3)"
            border_glow = "0px 0px 8px rgba(239, 68, 68, 0.15)" if t["waste_spent"] > 0 else "0px 0px 8px rgba(245, 158, 11, 0.15)"
            
            st.markdown(f"""
            <div class='glass-card' style='border-color: {color_border}; box-shadow: {border_glow};'>
                <div style='display: flex; justify-content: space-between;'>
                    <h4 style='margin: 0; color: #a5b4fc;'>📁 Category: '{t["category_name"]}' ({t["category_type"]})</h4>
                    <span style='font-size: 0.85rem; padding: 4px 10px; background: rgba(255,255,255,0.08); border-radius: 20px;'>AI Status: Leakage Found</span>
                </div>
                <div style='margin-top: 10px; display: flex; gap: 40px;'>
                    <div><b>Monthly spent:</b> ₹{t["monthly_spent"]:,.2f}</div>
                    <div style='color: #ef4444;'><b>Unnecessary Waste:</b> ₹{t["waste_spent"]:,.2f}</div>
                </div>
                <p style='color: #9ca3af; margin: 10px 0 0 0;'><b>💡 AI Advisory:</b> {t["reason"]}</p>
                <div style='margin-top: 12px; font-weight: bold; color: #10b981;'>
                    Potential Saving: ₹{t["recommended_reduction"]:,.2f}/month (₹{t["yearly_savings_impact"]:,.2f}/year)
                </div>
            </div>
            """, unsafe_allow_html=True)
            
        # Reallocation simulator form
        st.markdown("<h4 style='color: #10b981; margin-top: 25px;'>2. Savings Growth & Reallocation Simulator</h4>", unsafe_allow_html=True)
        st.write("Toggle categories off or reduce limits to see live reallocated savings projections:")
        
        cList = [c["name"] for c in categories_list if c["budget_limit"] > 0]
        
        if len(cList) < 2:
            st.info("Ensure you have at least 2 active categories with budget limits above ₹0 to test reallocation.")
        else:
            with st.form("reallocate_form"):
                re1, re2, re3 = st.columns(3)
                with re1:
                    source_cat = st.selectbox("Cut / Reduce Category", cList)
                with re2:
                    reduction_val = st.number_input("Reduction Amount (₹)", min_value=1.0, step=100.0)
                with re3:
                    # Target categories (only Savings or other essential fields)
                    target_cats = [c["name"] for c in categories_list if c["name"] != source_cat]
                    target_cat = st.selectbox("Redirect Saved Money To", target_cats)
                    
                confirm_re = st.form_submit_button("Reallocate & Shift Limits")
                
                if confirm_re:
                    try:
                        res = APIClient.reallocate_funds(source_cat, target_cat, reduction_val)
                        st.success(f"✓ Projections Active! {res['message']}")
                        st.rerun()
                    except Exception as e:
                        st.error(f"❌ Error applying reallocation: {e}")

# ==========================================
# 6. SMART PURCHASE ADVISOR (TIME-SERIES FORECASTS)
# ==========================================
elif menu == "🛒 Smart Purchase Advisor":
    st.subheader("🛒 Smart AI Purchase Advisor & Commodity Trends")
    st.write(
        "Using auto-regressive time-series models, we analyze daily commodity prices to predict future trends. "
        "The Recommendation Engine flags high-confidence buying opportunities to pre-empt rising costs."
    )
    
    # Threshold Tuners
    cThresh1, cThresh2 = st.columns(2)
    with cThresh1:
        conf_slider = st.slider("Forecasting Confidence Threshold", 0.10, 0.95, 0.60)
    with cThresh2:
        price_inc_slider = st.slider("Price Spike Detection Trigger (%)", 1.0, 15.0, 3.0)
        
    # Get purchase recommendations
    try:
        recommendations = APIClient.get_purchase_recommendations(confidence=conf_slider, price_inc=price_inc_slider)
    except Exception:
        st.warning("No price logs collected. Wait for the crawler or seed mock data.")
        st.stop()
        
    # Display the buy recommendations in grid
    st.markdown("<h4 style='color: #6366f1;'>1. High-Confidence Pre-Emptive Buy Recommendations</h4>", unsafe_allow_html=True)
    
    buy_now_recs = [r for r in recommendations if r["action"] == "Buy Now"]
    
    if not buy_now_recs:
        st.info("⚖️ No pre-emptive buys recommended currently. Commodity price models show flat indices or low confidence spikes.")
    else:
        # Display Buy Now cards in columns
        for idx, r in enumerate(buy_now_recs):
            st.markdown(f"""
            <div class='glass-card' style='border-color: rgba(245, 158, 11, 0.4); box-shadow: 0 0 15px rgba(245, 158, 11, 0.15);'>
                <div style='display: flex; justify-content: space-between;'>
                    <h3 style='margin: 0; color: #f59e0b;'>⚠️ BUY NOW: {r["product_name"]}</h3>
                    <span style='font-size: 0.85rem; padding: 4px 10px; background: rgba(245, 158, 11, 0.2); color: #fef3c7; border-radius: 20px; font-weight: bold;'>Spike Alert</span>
                </div>
                <div style='margin: 12px 0; font-size: 1.05rem;'>
                    <b>Current Price:</b> ₹{r["current_price"]:,.2f} | <b>Predicted (7-days):</b> ₹{r["predicted_price"]:,.2f} 
                    (<span style='color: #ef4444;'>+{r["price_change_pct"]:.1f}%</span>)
                </div>
                <p style='color: #fef3c7; margin: 0;'><b>Explainable AI Advisor:</b> {r["explanation"]}</p>
            </div>
            """, unsafe_allow_html=True)
            
    st.markdown("---")
    
    # 2. Detailed Price Trend Plotting
    st.markdown("<h4 style='color: #a5b4fc;'>2. Time-Series Historical & Prediction Visualizer</h4>", unsafe_allow_html=True)
    st.caption("Select a tracked product to plot its historical pricing data and future AI-predicted trend curve.")
    
    product_options = list(BASE_PRICES.keys())
    selected_product = st.selectbox("Select Tracked Product Index", product_options)
    
    # Get price trends
    try:
        trend = APIClient.get_price_trends(selected_product, forecast_days=15)
        
        hist_df = pd.DataFrame(trend["historical"])
        fore_df = pd.DataFrame(trend["forecast"])
        
        hist_df['date'] = pd.to_datetime(hist_df['date'])
        fore_df['date'] = pd.to_datetime(fore_df['date'])
        
        colP1, colP2 = st.columns([2, 1])
        
        with colP1:
            fig, ax = plt.subplots(figsize=(9, 4.8))
            
            # Plot historical
            ax.plot(hist_df['date'], hist_df['price'], label='Actual Price (Historical)', linewidth=2.5, color='#3b82f6', marker='o', markersize=4)
            
            # Combine last actual and first forecast for contiguous line
            comb_dates = [hist_df['date'].iloc[-1]] + list(fore_df['date'])
            comb_prices = [hist_df['price'].iloc[-1]] + list(fore_df['price'])
            
            # Plot forecast
            ax.plot(comb_dates, comb_prices, label='Predicted Price (Next 15 Days)', linewidth=2.5, linestyle='--', color='#f59e0b', marker='s', markersize=4)
            
            # Plot confidence boundaries (shading)
            conf = trend["confidence"]
            # Estimate a boundary standard deviation from current price
            # Confidence close to 1.0 means tight bounds; low confidence means wide bounds
            vol_estimate = (1.0 - conf) * hist_df['price'].std() if len(hist_df) > 1 else (1.0 - conf) * 5.0
            
            lower_bound = [p - (vol_estimate * np.sqrt(i)) for i, p in enumerate(comb_prices)]
            upper_bound = [p + (vol_estimate * np.sqrt(i)) for i, p in enumerate(comb_prices)]
            
            ax.fill_between(comb_dates, lower_bound, upper_bound, alpha=0.1, color='#f59e0b', label=f'Confidence Band ({conf*100:.0f}%)')
            
            ax.set_ylabel("Price (₹)", fontsize=10)
            ax.set_title(f"{selected_product} price trend analysis", fontsize=12, color='#e5e7eb', weight='bold')
            plt.xticks(rotation=45)
            ax.legend(facecolor='#1e293b', edgecolor='none', labelcolor='white')
            
            fig.patch.set_facecolor('#111827')
            ax.set_facecolor('#1e293b')
            st.pyplot(fig)
            
        with colP2:
            # Card for this selected product
            # Find in recommendations
            selected_rec = next((r for r in recommendations if r["product_name"] == selected_product), None)
            
            if selected_rec:
                action_pill = "#10b981" if selected_rec["action"] == "Wait" else ("#f59e0b" if selected_rec["action"] == "Buy Now" else "#6b7280")
                st.markdown(f"""
                <div class='glass-card' style='height: 100%; border-left: 5px solid {action_pill};'>
                    <h3 style='margin: 0; color: #a5b4fc;'>{selected_product}</h3>
                    <div style='font-size: 0.95rem; color: #9ca3af; margin: 5px 0 15px 0;'>Category Priority: {"🟢 Essential Need" if selected_rec["is_essential"] else "🟡 Discretionary Want"}</div>
                    
                    <div style='margin-bottom: 12px;'>
                        <div style='font-size: 0.8rem; color: #9ca3af;'>AI ADVICE STATUS</div>
                        <div style='font-size: 1.5rem; font-weight: 800; color: {action_pill};'>{selected_rec["action"].upper()}</div>
                    </div>
                    
                    <div style='margin-bottom: 12px;'>
                        <div style='font-size: 0.8rem; color: #9ca3af;'>PREDICTED PRICE SHIFT</div>
                        <div style='font-size: 1.2rem; font-weight: 700;'>{selected_rec["price_change_pct"]:+.1f}%</div>
                    </div>
                    
                    <div>
                        <div style='font-size: 0.8rem; color: #9ca3af;'>MODEL CONFIDENCE</div>
                        <div style='font-size: 1.2rem; font-weight: 700;'>{selected_rec["confidence"]*100:.0f}%</div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                
    except Exception as ex:
        st.error(f"Error drawing trend for {selected_product}: {ex}")

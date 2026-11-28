
import streamlit as st
import pandas as pd
import os
import matplotlib.pyplot as plt

st.set_page_config(
    page_title="Expense Tracker",
    page_icon="💰",
    layout="wide"
)
st.markdown("""
<style>
[data-testid="stMetricValue"] {
    transform: translateY(-10px);
}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<style>

.st-key-spending_card {
    background-color: #EAF2FF;
    border-radius: 12px;
}

.st-key-transactions_card {
    background-color: #F1EAFE;
    border-radius: 12px;
}

.st-key-average_card {
    background-color: #E8F6EF;
    border-radius: 12px;
}
.st-key-monthly_spending_card {
    background-color: #EAF2FF;
    border-radius: 12px;
}

.st-key-monthly_transactions_card {
    background-color: #F1EAFE;
    border-radius: 12px;
}

.st-key-monthly_average_card {
    background-color: #E8F6EF;
    border-radius: 12px;
}

</style>
""", unsafe_allow_html=True)



path1 = "expense_tracker.csv"

st.title("💰 Expense Tracker")
st.caption("Track your daily spending and understand where your money goes.")

# ---------------- SIDEBAR: ADD EXPENSE ----------------

with st.sidebar:
    st.header("Add New Expense")

    expense_name = st.text_input("Expense Name")
    expense_amount = st.number_input("Expense Amount", min_value=0.0)

    expense_category = st.selectbox(
        "Category",
        ("Food", "Travel", "Shopping", "Grocery", "Enjoyment", "Other")
    )

    expense_date = st.date_input("Expense Date")

    if st.button("Add Expense"):

        if expense_name.strip() == "":
            st.warning("Please enter an expense name.")

        elif expense_amount <= 0:
            st.warning("Amount must be greater than zero.")

        else:
            user_input = {
                "Expense Name": expense_name,
                "Expense Amount": expense_amount,
                "Expense Category": expense_category,
                "Expense Date": expense_date
            }

            new_expense_df = pd.DataFrame([user_input])

            if os.path.exists(path1):
                csv_file = pd.read_csv(path1)

                combined_df = pd.concat(
                    [new_expense_df, csv_file],
                    ignore_index=True
                )
            else:
                combined_df = new_expense_df

            combined_df.to_csv(path1, index=False)

            st.success("Expense added successfully!")

# ---------------- LOAD DATA ----------------

if os.path.exists(path1):
    expense_df = pd.read_csv(path1)
else:
    expense_df = pd.DataFrame(
        columns=[
            "Expense Name",
            "Expense Amount",
            "Expense Category",
            "Expense Date"
        ]
    )

expense_df["Expense Date"] = pd.to_datetime(
    expense_df["Expense Date"],
    errors="coerce"
)

expense_df["Month"] = expense_df["Expense Date"].dt.strftime("%B %Y")


# ---------------- OVERALL SUMMARY ----------------

total_amount = expense_df["Expense Amount"].sum()
overall_average = expense_df["Expense Amount"].mean()

if pd.isna(overall_average):
    overall_average = 0

st.subheader("Overall Summary")
st.caption("Your spending across all recorded expenses")

col1, col2, col3 = st.columns(3, gap="small")

with col1:
    with st.container(border=True, height=120,key="spending_card"):
        st.caption("💰 Total Spending")
        st.metric(label="", value=f"₹{total_amount:,.2f}", border=False)

with col2:
    with st.container(border=True, height=120 ,key="transactions_card"):
        st.caption("🧾 Total Transactions")
        st.metric(label="", value=len(expense_df), border=False)

with col3:
    with st.container(border=True, height=120,key="average_card"):
        st.caption("📊 Average Expense")
        st.metric(label="", value=f"₹{overall_average:,.2f}", border=False)
# ---------------- MONTH FILTER ----------------

months = expense_df["Month"].dropna().unique()

if len(months) > 0:

    month_col, space1, space2 = st.columns([1, 1, 2])

    with month_col:
        selected_months = st.selectbox("Select Month", months)

    monthly_df = expense_df[
        expense_df["Month"] == selected_months
    ]

    # ---------------- MONTHLY SUMMARY ----------------

    monthly_total = monthly_df["Expense Amount"].sum()
    monthly_average = monthly_df["Expense Amount"].mean()

    if pd.isna(monthly_average):
        monthly_average = 0

    st.subheader(f"Monthly Overview - {selected_months}")

    col1, col2, col3 = st.columns(3, gap="medium")

    with col1:
        with st.container(border=True, height=120,key="monthly_spending_card"):
            st.caption("📅 Monthly Spending")
            st.metric(label="", value=f"₹{monthly_total:,.2f}", border=False)

    with col2:
        with st.container(border=True, height=120,key="monthly_transactions_card"):
            st.caption("🧾 Transactions")
            st.metric(label="", value=len(monthly_df), border=False)

    with col3:
        with st.container(border=True, height=120,key="monthly_average_card"):
            st.caption("📊 Average Expense")
            st.metric(label="", value=f"₹{monthly_average:,.2f}", border=False)

    # ---------------- CHARTS ----------------

    st.subheader("Spending Insights")
    st.caption("Visual breakdown of your spending habits")

    chart1, chart2 = st.columns(2)

    # Category-wise pie chart
    with chart1:

        st.write("Category-wise Spending")

        group_category_amount = monthly_df.groupby(
            "Expense Category"
        )["Expense Amount"].sum()

        if not group_category_amount.empty:

            fig1, ax1 = plt.subplots()

            ax1.pie(
                group_category_amount,
                labels=group_category_amount.index,
                autopct="%1.1f%%"
            )

            ax1.axis("equal")
            st.pyplot(fig1)
            plt.close(fig1)

        else:
            st.info("No category data available.")

    # Monthly bar chart
    with chart2:

        st.write("Monthly Spending")

        monthly_summary = expense_df.groupby("Month")[
            "Expense Amount"
        ].sum()

        st.bar_chart(monthly_summary)

else:
    st.info("Add your first expense to see your dashboard.")


# ---------------- EXPENSE HISTORY ----------------

with st.expander("📋 View Expense History"):
    st.dataframe(expense_df, use_container_width=True)

import streamlit as st
from expense import add_expense, get_expenses

st.title("💸 Expenses")
st.caption("Track daily cafe expenses")

# -----------------------------
# ADD EXPENSE
# -----------------------------

st.subheader("➕ Add Expense")

col1, col2 = st.columns(2)

with col1:
    description = st.text_input("Description")

    rate = st.number_input(
        "Rate",
        min_value=0.0,
        step=1.0
    )

    quantity = st.number_input(
        "Quantity",
        min_value=0.0,
        step=1.0
    )

with col2:
    payment_method = st.selectbox(
        "Payment Method",
        ["Cash", "UPI"]
    )

    notes = st.text_input("Notes")

    total_amount = rate * quantity

    st.metric(
        "Total Expense",
        f"₹{total_amount:,.2f}"
    )


# -----------------------------
# ADD BUTTON
# -----------------------------

if st.button("Add Expense", use_container_width=True):

    if not description.strip():
        st.error("Please enter a description.")

    elif rate <= 0:
        st.error("Rate must be greater than 0.")

    elif quantity <= 0:
        st.error("Quantity must be greater than 0.")

    else:
        add_expense(
            description=description.strip(),
            rate=rate,
            quantity=quantity,
            payment_method=payment_method,
            notes=notes.strip()
        )

        st.success("Expense added successfully!")
        st.rerun()


# -----------------------------
# EXPENSE HISTORY
# -----------------------------

st.divider()

st.subheader("📋 Expense History")

expenses = get_expenses()

if expenses:
    st.dataframe(
        expenses,
        use_container_width=True,
        hide_index=True
    )
else:
    st.info("No expense records available yet.")
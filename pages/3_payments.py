import streamlit as st

from customer import get_customers
from payments import (
    get_customer_financials,
    receive_customer_payment,
    get_payment_history
)


st.title("💰 Payments")
st.caption("Manage payments, Udhar and Advance")


# =========================================================
# TABS
# =========================================================

tab1, tab2 = st.tabs([
    "💵 Receive Payment",
    "📋 Payment History"
])


# =========================================================
# RECEIVE PAYMENT
# =========================================================

with tab1:

    st.subheader("Receive Customer Payment")

    customers = get_customers()

    if not customers:

        st.warning(
            "No customers available. Please add a customer first."
        )

    else:

        customer_names = [
            customer["customer_name"]
            for customer in customers
        ]

        selected_customer = st.selectbox(
            "Customer",
            customer_names
        )

        # ---------------------------------------------
        # CURRENT CUSTOMER POSITION
        # ---------------------------------------------

        financials = get_customer_financials(
            selected_customer
        )

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric(
                "Pending Udhar",
                f"₹{financials['pending']:,.2f}"
            )

        with col2:
            st.metric(
                "Current Advance",
                f"₹{financials['advance']:,.2f}"
            )

        with col3:

            net = financials["net"]

            if net > 0:

                st.metric(
                    "Net Position",
                    f"₹{net:,.2f}"
                )

            elif net < 0:

                st.metric(
                    "Net Position",
                    f" ₹{abs(net):,.2f}"
                )

            else:

                st.metric(
                    "Net Position",
                    "₹0"
                )

        st.divider()

        # ---------------------------------------------
        # PAYMENT DETAILS
        # ---------------------------------------------

        col1, col2 = st.columns(2)

        with col1:

            payment_amount = st.number_input(
                "Payment Amount (₹)",
                min_value=0.0,
                step=10.0,
                value=0.0
            )

        with col2:

            payment_method = st.selectbox(
                "Payment Method",
                [
                    "Cash",
                    "UPI"
                ]
            )

        bonus_amount = st.number_input(
            "Bonus Amount (₹)",
            min_value=0.0,
            step=10.0,
            value=0.0,
            help="Optional bonus decided by the owner."
        )

        notes = st.text_input(
            "Notes",
            placeholder="Optional"
        )

        # ---------------------------------------------
        # PREVIEW
        # ---------------------------------------------

        if payment_amount > 0:

            pending_cleared = min(
                payment_amount,
                financials["pending"]
            )

            remaining = max(
                0,
                payment_amount - pending_cleared
            )

            new_advance = (
                remaining +
                bonus_amount
            )

            st.info(
                f"Pending cleared: ₹{pending_cleared:,.2f}  |  "
                f"New advance: ₹{new_advance:,.2f}"
            )

        # ---------------------------------------------
        # RECEIVE PAYMENT
        # ---------------------------------------------

        if st.button(
            "💵 Receive Payment",
            use_container_width=True
        ):

            if payment_amount <= 0:

                st.error(
                    "Payment amount must be greater than 0."
                )

            else:

                result = receive_customer_payment(
                    customer_name=selected_customer,
                    amount=payment_amount,
                    payment_method=payment_method,
                    bonus_amount=bonus_amount,
                    notes=notes.strip()
                )

                if result["success"]:

                    st.success(
                        "Payment recorded successfully!"
                    )

                    st.write(
                        f"**Udhar cleared:** "
                        f"₹{result['udhar_cleared']:,.2f}"
                    )

                    st.write(
                        f"**New Advance:** "
                        f"₹{result['new_advance']:,.2f}"
                    )

                    st.write(
                        f"**Remaining Pending:** "
                        f"₹{result['pending']:,.2f}"
                    )

                    st.rerun()

                else:

                    st.error(
                        result["message"]
                    )


# =========================================================
# PAYMENT HISTORY
# =========================================================

with tab2:

    st.subheader("Payment History")

    payments = get_payment_history()

    if payments:

        st.dataframe(
            payments,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info(
            "No payment records available yet."
        )

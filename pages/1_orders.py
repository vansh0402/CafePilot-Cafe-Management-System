import streamlit as st

from customer import get_customers, add_customer
from dishes import get_dishes
from orders import add_order, get_orders
from payments import (
    get_customer_financials,
    process_order_payment
)
st.title("🧾 Orders")
st.caption("Create orders and complete checkout in one place")
# =====================================================
# NEW CUSTOMER POPUP
# =====================================================

@st.dialog("🆕 New Customer")
def new_customer_dialog(customer_name):

    st.write("This customer is not available in your customer list.")

    st.text_input(
        "Customer Name",
        value=customer_name,
        disabled=True
    )

    phone = st.text_input(
        "Phone Number",
        placeholder="Enter phone number"
    )

    col1, col2 = st.columns(2)

    with col1:
        if st.button("Add Customer", use_container_width=True):

            if not phone.strip():
                st.error("Please enter phone number.")

            else:
                try:
                    add_customer(
                        customer_name=customer_name.strip(),
                        phone=phone.strip()
                    )

                    st.session_state["selected_customer"] = (
                        customer_name.strip()
                    )

                    st.success(
                        f"Customer '{customer_name}' added successfully!"
                    )

                    st.rerun()

                except Exception as e:
                    st.error(f"Error: {e}")

    with col2:
        if st.button("Cancel", use_container_width=True):
            st.rerun()

# =====================================================
# CREATE ORDER
# =====================================================

st.subheader("➕ Create New Order")

customers = get_customers()
dishes = get_dishes()

if not customers:

    st.warning(
        "No customers available. Type a new customer name to add one."
    )

elif not dishes:

    st.warning("No dishes available. Please add a dish first.")

else:

    customer_options = {
        customer["customer_name"]: customer
        for customer in customers
    }

    dish_options = {
        f'{dish["dish_name"]} - ₹{float(dish["price"]):,.2f}': dish
        for dish in dishes
    }

    # -------------------------------------------------
    # CUSTOMER
    # -------------------------------------------------

    col1, col2 = st.columns(2)

    with col1:

        customer_names = list(customer_options.keys())

        default_customer = st.session_state.pop(
            "selected_customer",
            None
        )

        default_index = (
            customer_names.index(default_customer)
            if default_customer in customer_names
            else None
        )
        if st.session_state.get("reset_order_form", False):
            st.session_state["customer_select"] = None
            st.session_state["dish_select"] = "Select a dish"
            st.session_state["reset_order_form"] = False
        
        selected_customer = st.selectbox(
            "Customer",
            customer_names,
            index=default_index,
            placeholder="Search or type customer name...",
            accept_new_options=True,
            key="customer_select"
        )

        if (
            selected_customer
            and selected_customer not in customer_options
        ):
            new_customer_dialog(selected_customer)

    # -------------------------------------------------
    # DISH
    # -------------------------------------------------

    with col2:

        selected_dish = st.selectbox(
            "Dish",
            ["Select a dish"] + list(dish_options.keys()),
            key="dish_select"
        )

    # -------------------------------------------------
    # QUANTITY AND ORDER TYPE
    # -------------------------------------------------

    col1, col2 = st.columns(2)

    with col1:
        quantity = st.number_input(
            "Quantity",
            min_value=1,
            value=1,
            step=1
        )

    with col2:
        order_type = st.selectbox(
            "Order Type",
            ["Dine In", "Take Away", "Delivery"]
        )

    # -------------------------------------------------
    # ADJUSTMENT
    # -------------------------------------------------

    col1, col2 = st.columns(2)

    with col1:
        adjustment_type = st.selectbox(
            "Adjustment",
            ["None", "Discount", "Extra Charge"]
        )

    with col2:
        adjustment_amount = st.number_input(
            "Adjustment Amount (₹)",
            min_value=0.0,
            value=0.0,
            step=10.0,
            disabled=(adjustment_type == "None")
        )

    # -------------------------------------------------
    # ORDER TOTAL
    # -------------------------------------------------

    order_total = 0.0

    if selected_dish != "Select a dish":

        dish = dish_options[selected_dish]

        unit_price = float(dish["price"])
        subtotal = unit_price * quantity

        if adjustment_type == "Discount":
            adjustment = -adjustment_amount
        elif adjustment_type == "Extra Charge":
            adjustment = adjustment_amount
        else:
            adjustment = 0.0

        order_total = max(0.0, subtotal + adjustment)

        col1, col2, col3 = st.columns(3)

        col1.metric("Unit Price", f"₹{unit_price:,.2f}")
        col2.metric("Subtotal", f"₹{subtotal:,.2f}")
        col3.metric("Order Total", f"₹{order_total:,.2f}")

    # -------------------------------------------------
    # CUSTOMER FINANCIAL POSITION
    # -------------------------------------------------

    customer_financials = None

    if (
        selected_customer
        and selected_customer in customer_options
    ):

        try:
            customer_financials = get_customer_financials(
                selected_customer
            )

            st.divider()
            st.subheader("💰 Customer Balance")

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Available Advance",
                f"₹{customer_financials['advance']:,.2f}"
            )

            col2.metric(
                "Previous Pending",
                f"₹{customer_financials['pending']:,.2f}"
            )

            col3.metric(
                "Net Position",
                f"₹{customer_financials['net']:,.2f}"
            )

        except Exception as e:
            st.error(f"Could not load customer balance: {e}")

    # -------------------------------------------------
    # CHECKOUT
    # -------------------------------------------------

    if selected_dish != "Select a dish":

        available_advance = (
            float(customer_financials["advance"])
            if customer_financials
            else 0.0
        )

        advance_to_use = min(
            available_advance,
            order_total
        )

        remaining_after_advance = max(
            0.0,
            order_total - advance_to_use
        )

        st.divider()
        st.subheader("🧾 Checkout")

        st.write(
            f"**Order amount:** ₹{order_total:,.2f}"
        )

        st.write(
            f"**Advance to be used:** ₹{advance_to_use:,.2f}"
        )

        st.write(
            f"**Remaining after advance:** "
            f"₹{remaining_after_advance:,.2f}"
        )

        paid_amount = st.number_input(
            "Additional Payment Received (₹)",
            min_value=0.0,
            max_value=100000.0,
            value=0.0,
            key="checkout_paid_amount"
        )

        payment_method = st.selectbox(
            "Payment Method",
            ["Cash", "UPI", "Card", "Other"],
            key="checkout_payment_method"
        )

        notes = st.text_input(
            "Payment Notes (optional)",
            key="checkout_notes"
        )

        estimated_pending = max(
            0.0,
            remaining_after_advance - paid_amount
        )

        st.metric(
            "Estimated Pending After Checkout",
            f"₹{estimated_pending:,.2f}"
        )

        if st.button(
            "🟢 Place Order & Complete Checkout",
            use_container_width=True,
            type="primary",
            key="place_order_button"            
        ):
            if not selected_customer:
                st.error("Please select a customer.")

            elif selected_customer not in customer_options:
                st.error("Please add the new customer first.")

            else:

                try:

                    # Create the order exactly once.
                    order_id = add_order(
                        customer_name=selected_customer,
                        dish_name=dish_options[selected_dish]["dish_name"],
                        quantity=quantity,
                        adjustment_amount=adjustment_amount,
                        adjustment_type=adjustment_type,
                        order_type=order_type
                    )

                    if not order_id:
                        st.error("Could not create order.")

                    else:

                        # Process advance and additional payment.
                        result = process_order_payment(
                            order_id=order_id,
                            payment_method=payment_method,
                            paid_amount=paid_amount,
                            bonus_amount=0,
                            notes=notes
                        )
                        st.write("DEBUG CHECKOUT RESULT:", result)

                        if result.get("success"):

                            st.session_state["last_checkout_result"] = result

                            st.success(
                                f"Order #{order_id} created successfully!"
                            )
                            st.rerun()

                        else:

                            st.error(
                                f"Order #{order_id} was created, "
                                "but checkout failed: "
                                f"{result.get('message', 'Unknown error')}"
                            )

                            st.warning(
                                "Please do not place the order again. "
                                "The order already exists. Resolve checkout "
                                "before retrying payment."
                            )

                except Exception as e:
                    st.error(f"Error: {e}")


# =====================================================
# LAST CHECKOUT RESULT
# =====================================================

last_result = st.session_state.get("last_checkout_result")

if last_result:

    st.divider()
    st.subheader("✅ Last Checkout Result")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Advance Used",
        f"₹{last_result['advance_used']:,.2f}"
    )

    col2.metric(
        "Remaining Advance",
        f"₹{last_result['current_advance']:,.2f}"
    )

    col3.metric(
        "Pending Udhar",
        f"₹{last_result['pending']:,.2f}"
    )

    st.write(
        f"**Order Status:** {last_result['payment_status']}"
    )


# =====================================================
# PAYMENT DIALOG FOR EXISTING ORDERS
# =====================================================

@st.dialog("💰 Receive Payment")
def receive_order_payment_dialog(order):
    order_id = order["order_id"]
    total_amount = float(order["total_amount"] or 0)

    st.markdown(f"### Order #{order_id}")
    st.write(f"**Customer:** {order['customer_name']}")
    st.write(f"**Dish:** {order['dish_name']} × {order['quantity']}")
    st.metric("Order Total", f"₹{total_amount:,.2f}")
    st.caption("Enter the amount you are receiving now for this existing order.")

    payment_amount = st.number_input(
        "Payment Received (₹)",
        min_value=0.0,
        step=10.0,
        value=0.0,
        key=f"dialog_payment_amount_{order_id}",
    )

    payment_method = st.selectbox(
        "Payment Method",
        ["Cash", "UPI", "Card", "Other"],
        key=f"dialog_payment_method_{order_id}",
    )

    payment_notes = st.text_input(
        "Notes (optional)",
        key=f"dialog_payment_notes_{order_id}",
        placeholder="e.g. partial payment received",
    )

    save_col, cancel_col = st.columns(2)

    with save_col:
        if st.button(
            "✅ Confirm Payment",
            type="primary",
            use_container_width=True,
            key=f"confirm_dialog_payment_{order_id}",
        ):
            if payment_amount <= 0:
                st.error("Please enter an amount greater than ₹0.")
            else:
                try:
                    payment_result = process_order_payment(
                        order_id=order_id,
                        payment_method=payment_method,
                        paid_amount=payment_amount,
                        bonus_amount=0,
                        notes=payment_notes,
                    )

                    if payment_result.get("success"):
                        st.session_state.pop(f"dialog_payment_amount_{order_id}", None)
                        st.session_state.pop(f"dialog_payment_method_{order_id}", None)
                        st.session_state.pop(f"dialog_payment_notes_{order_id}", None)
                        st.success(f"Payment received for Order #{order_id}!")
                        st.rerun()
                    else:
                        st.error(payment_result.get("message", "Payment could not be saved."))
                except Exception as e:
                    st.error(f"Could not save payment: {e}")

    with cancel_col:
        if st.button(
            "Cancel",
            use_container_width=True,
            key=f"cancel_dialog_payment_{order_id}",
        ):
            st.rerun()


# =====================================================
# ORDER HISTORY + PAYMENT ACTION
# =====================================================

st.divider()
st.subheader("📋 Order History")

orders = get_orders()

if orders:
    for order in orders:
        order_id = order["order_id"]
        total_amount = float(order["total_amount"] or 0)

        with st.container(border=True):
            col1, col2, col3 = st.columns([3, 3, 1.5])

            with col1:
                st.markdown(f"**Order #{order_id} — {order['customer_name']}**")
                st.caption(
                    f"{order['dish_name']} × {order['quantity']} · "
                    f"{order['order_type']}"
                )

            with col2:
                st.markdown(f"**Amount:** ₹{total_amount:,.2f}")
                st.caption(f"Payment status: {order['payment_status']}")

            with col3:
                if st.button(
                    "💰 Payment",
                    key=f"history_payment_{order_id}",
                    use_container_width=True,
                ):
                    receive_order_payment_dialog(order)
else:
    st.info("No orders available yet.")

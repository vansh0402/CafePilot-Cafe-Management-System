import streamlit as st
from customer import add_customer, get_customers, search_customers, update_customer, get_customer_balance
from orders import get_orders

st.set_page_config(page_title="CafePilot - Customers", page_icon="👥", layout="wide")
st.title("👥 Customers")
st.caption("Manage customer profiles, order history, advance and pending udhar.")

def money(value):
    try:
        return f"₹{float(value or 0):,.2f}"
    except (TypeError, ValueError):
        return "₹0.00"

# Search customers
search_text = st.text_input(
    "🔍 Search Customer",
    placeholder="Search by name or phone...",
    key="customer_page_search",
)

try:
    customer_rows = search_customers(search_text.strip()) if search_text.strip() else get_customers()
except Exception as exc:
    st.error(f"Could not load customers: {exc}")
    st.stop()

customer_names = [str(row.get("customer_name", "")).strip()
                  for row in customer_rows if row.get("customer_name")]

# Keep selection valid when search results change.
if "customer_page_selected_name" not in st.session_state:
    st.session_state.customer_page_selected_name = customer_names[0] if customer_names else ""
elif st.session_state.customer_page_selected_name not in customer_names:
    st.session_state.customer_page_selected_name = customer_names[0] if customer_names else ""

left, right = st.columns([1, 2], gap="large")

with left:
    st.subheader("➕ Add Customer")
    with st.form("add_customer_form", clear_on_submit=True):
        new_name = st.text_input("Customer Name", placeholder="Enter customer name")
        new_phone = st.text_input("Phone (optional)", placeholder="Enter phone number")
        add_submitted = st.form_submit_button("Add Customer", use_container_width=True, type="primary")

    if add_submitted:
        clean_name = new_name.strip()
        clean_phone = new_phone.strip() or None
        if not clean_name:
            st.error("Customer name is required.")
        else:
            try:
                existing = get_customers()
                duplicate = any(
                    str(row.get("customer_name", "")).strip().casefold() == clean_name.casefold()
                    and str(row.get("phone") or "").strip() == (clean_phone or "")
                    for row in existing
                )
                if duplicate:
                    st.warning("This customer with the same name and phone already exists.")
                else:
                    add_customer(clean_name, clean_phone)
                    st.session_state.customer_page_selected_name = clean_name
                    st.success(f"Customer '{clean_name}' added successfully.")
                    st.rerun()
            except Exception as exc:
                st.error(f"Could not add customer: {exc}")

    st.divider()
    st.subheader("✏️ Update Customer Details")
    if customer_names:
        edit_customer_name = st.selectbox(
            "Choose customer to update",
            customer_names,
            key="customer_page_edit_select",
        )
        # Fetch all rows so we can resolve ID and current phone reliably.
        all_rows = get_customers()
        edit_row = next(
            (row for row in all_rows
             if str(row.get("customer_name", "")).strip() == edit_customer_name),
            None,
        )
        if edit_row:
            with st.form("update_customer_form"):
                edited_name = st.text_input("Customer Name", value=str(edit_row.get("customer_name") or ""))
                edited_phone = st.text_input("Phone", value=str(edit_row.get("phone") or ""))
                update_submitted = st.form_submit_button("Save Changes", use_container_width=True)

            if update_submitted:
                if not edited_name.strip():
                    st.error("Customer name cannot be empty.")
                else:
                    try:
                        update_customer(edit_row["customer_id"], edited_name.strip(), edited_phone.strip() or None)
                        st.session_state.customer_page_selected_name = edited_name.strip()
                        st.success("Customer details updated.")
                        st.rerun()
                    except Exception as exc:
                        st.error(f"Could not update customer: {exc}")
    else:
        st.caption("Add a customer to enable editing.")

with right:
    st.subheader("📋 Customer Overview")
    if customer_names:
        selected_customer = st.selectbox(
            "Select customer",
            customer_names,
            index=(customer_names.index(st.session_state.customer_page_selected_name)
                   if st.session_state.customer_page_selected_name in customer_names else 0),
            key="customer_page_overview_select",
        )
        st.session_state.customer_page_selected_name = selected_customer

        try:
            balance = get_customer_balance(selected_customer) or {"advance": 0, "udhar": 0}
            advance = float(balance.get("advance", 0) or 0)
            udhar = float(balance.get("udhar", 0) or 0)
            m1, m2 = st.columns(2)
            m1.metric("💰 Available Advance", money(advance))
            m2.metric("⏳ Pending Udhar", money(udhar))
        except Exception as exc:
            st.error(f"Could not calculate balance: {exc}")

        st.divider()
        st.subheader("🧾 Order History")
        try:
            all_orders = get_orders()
            customer_orders = [
                row for row in all_orders
                if str(row.get("customer_name", "")).strip().casefold() == selected_customer.casefold()
            ]
        except Exception as exc:
            customer_orders = []
            st.error(f"Could not load order history: {exc}")

        if customer_orders:
            display_rows = []
            for order in customer_orders:
                display_rows.append({
                    "Order ID": order.get("order_id", "—"),
                    "Date": order.get("order_date", order.get("created_at", "—")),
                    "Dish": order.get("dish_name", "—"),
                    "Quantity": order.get("quantity", "—"),
                    "Type": order.get("order_type", "—"),
                    "Order Total": money(order.get("total_amount", order.get("amount", 0))),
                    "Status": order.get("payment_status", order.get("status", "—")),
                })
            st.dataframe(display_rows, use_container_width=True, hide_index=True)
        else:
            st.info("No orders found for this customer yet.")

        st.caption("Balance figures use your existing get_customer_balance() function; if they seem wrong, we should verify the allocation logic in payments.py.")
    else:
        st.info("No customers available. Add a customer using the form on the left.")

st.divider()
with st.expander("👥 All Customers"):
    try:
        all_customers = get_customers()
        st.dataframe(
            [
                {
                    "Customer ID": row.get("customer_id"),
                    "Customer Name": row.get("customer_name"),
                    "Phone": row.get("phone") or "—",
                }
                for row in all_customers
            ],
            use_container_width=True,
            hide_index=True,
        )
        if not all_customers:
            st.info("No customers found.")
    except Exception as exc:
        st.error(f"Could not load customer list: {exc}")

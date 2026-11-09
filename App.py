import streamlit as st
from datetime import date, datetime
from collections import defaultdict
import pandas as pd
from orders import get_orders
from payments import get_customer_financials, get_payment_history
from customer import get_customers
from dishes import get_dishes
try:
    from expense import get_today_expenses
except ImportError:
    get_today_expenses = None


# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="CafePilot Dashboard",
    page_icon="☕",
    layout="wide",
)

st.title("☕ CafePilot Dashboard")
st.caption("Cafe management at a glance")

def as_float(value):
    try:
        return float(value or 0)
    except (TypeError, ValueError):
        return 0.0


def money(value):
    return f"₹{as_float(value):,.2f}"


def parse_date(value):
    if value is None:
        return None

    if isinstance(value, datetime):
        return value.date()

    if isinstance(value, date):
        return value

    if isinstance(value, str):
        try:
            return date.fromisoformat(value[:10])
        except ValueError:
            return None

    return None


def get_order_total(order):
    return as_float(
        order.get("total_amount", order.get("amount", 0))
    )


def get_order_datetime(order):
    return str(
        order.get("order_date", order.get("created_at", ""))
    )


# =========================================================
# LOAD DATA
# =========================================================

today = date.today()

orders = []
customers = []
payment_history = []

data_errors = []

try:
    orders = get_orders() or []
except Exception as exc:
    data_errors.append(f"Orders: {exc}")

try:
    customers = get_customers() or []
except Exception as exc:
    data_errors.append(f"Customers: {exc}")

try:
    payment_history = get_payment_history() or []
except Exception as exc:
    data_errors.append(f"Payments: {exc}")


for error in data_errors:
    st.warning(f"Could not load data — {error}")


# =========================================================
# TODAY'S ORDERS AND SALES
# =========================================================

todays_orders = []

for order in orders:
    order_date = parse_date(
        order.get("order_date", order.get("created_at"))
    )

    if order_date == today:
        todays_orders.append(order)


today_sales = sum(
    get_order_total(order)
    for order in todays_orders
)

today_order_count = len(todays_orders)


# =========================================================
# TODAY'S EXPENSES
# =========================================================

today_expenses = 0.0

if get_today_expenses is not None:
    try:
        today_expenses = as_float(get_today_expenses())
    except Exception as exc:
        st.warning(f"Could not load today's expenses: {exc}")
else:
    st.warning(
        "Today's expenses unavailable. "
        "Check that expense.py contains get_today_expenses()."
    )


# =========================================================
# PAYMENTS RECEIVED TODAY
# =========================================================

payments_received_today = 0.0

for payment in payment_history:
    payment_date = parse_date(payment.get("payment_date"))

    if payment_date == today:
        payments_received_today += as_float(
            payment.get("amount", 0)
        )


# =========================================================
# CUSTOMER FINANCIAL SUMMARY
# =========================================================

pending_udhar = 0.0
advance_credit = 0.0

for customer in customers:

    customer_name = (
        customer.get("customer_name")
        or customer.get("name")
    )

    if not customer_name:
        continue

    try:
        financial = get_customer_financials(customer_name)

        pending_udhar += as_float(
            financial.get("pending", 0)
        )

        advance_credit += as_float(
            financial.get("advance", 0)
        )

    except Exception as exc:
        st.warning(
            f"Could not load financials for {customer_name}: {exc}"
        )


# =========================================================
# DASHBOARD KPI CARDS
# =========================================================

st.subheader("📊 Business Overview")

row1 = st.columns(6)

row1[0].metric(
    "Today's Sales",
    money(today_sales)
)

row1[1].metric(
    "Today's Orders",
    today_order_count
)

row1[2].metric(
    "Payments Received Today",
    money(payments_received_today)
)

row1[3].metric(
    "Today's Expenses",
    money(today_expenses)
)

row1[4].metric(
    "Pending Udhar",
    money(pending_udhar)
)

row1[5].metric(
    "Available Advance Credit",
    money(advance_credit)
)

net_sales_after_expenses = today_sales - today_expenses

summary_col1, summary_col2 = st.columns(2)

with summary_col1:
    st.metric(
        "Today's Net Sales After Expenses",
        money(net_sales_after_expenses),
    )

# =========================================================
# RECENT UNPAID ORDERS
# =========================================================

st.subheader("🧾 Recent Unpaid Orders")

unpaid_orders = []

unpaid_statuses = {
    "unpaid",
    "pending",
    "partial",
    "partially paid",
    "partially_paid",
    "due",
    "udhar",
    "unpaid order",
}

for order in orders:

    status = str(
        order.get("payment_status", order.get("status", ""))
    ).strip().lower()

    # Only display orders whose stored status indicates an unpaid
    # or partially paid balance.
    if status in unpaid_statuses:
        unpaid_orders.append(order)


unpaid_orders.sort(
    key=get_order_datetime,
    reverse=True
)


if unpaid_orders:

    display_orders = []

    for order in unpaid_orders[:10]:

        display_orders.append({
            "Order ID": order.get("order_id", "—"),
            "Customer": order.get("customer_name", "—"),
            "Dish": order.get("dish_name", "—"),
            "Date": str(
                order.get("order_date", "—")
            ),
            "Order Total": money(
                get_order_total(order)
            ),
            "Status": order.get("payment_status", "—"),
        })

    st.dataframe(
        display_orders,
        use_container_width=True,
        hide_index=True
    )

else:
    st.success("🎉 No unpaid orders found!")


st.divider()


# =========================================================
# TOP-SELLING DISHES
# =========================================================

st.subheader("🍽️ Top-Selling Dishes")

dish_quantities = defaultdict(int)

for order in todays_orders:

    dish_name = order.get("dish_name")

    quantity = order.get("quantity", 0)

    if dish_name:
        dish_quantities[dish_name] += int(
            as_float(quantity)
        )


if dish_quantities:

    top_dishes = sorted(
        dish_quantities.items(),
        key=lambda item: item[1],
        reverse=True
    )[:5]

    st.dataframe(
        [
            {
                "Dish Name": dish,
                "Quantity Sold Today": quantity,
            }
            for dish, quantity in top_dishes
        ],
        use_container_width=True,
        hide_index=True
    )

else:
    st.info(
        "No dish-wise quantity data available for today's orders."
    )


# =========================================================
# MONTHLY VEG VS NON-VEG SALES AND ORDERS
# =========================================================

st.divider()
st.subheader("🥗 Monthly Veg vs Non-Veg Sales")

try:
    import plotly.express as px
    import calendar

    all_dishes = get_dishes() or []

    # Map dish names to food_type
    dish_food_types = {
        str(dish.get("dish_name", "")).strip().lower():
        str(dish.get("food_type", "")).strip().lower()
        for dish in all_dishes
    }

    # -----------------------------------------------------
    # MONTH SELECTOR
    # -----------------------------------------------------

    current_year = date.today().year
    current_month = date.today().month

    month_options = {
        f"{calendar.month_name[m]} {current_year}": (current_year, m)
        for m in range(1, 13)
    }

    selected_month_label = st.selectbox(
        "Select Month",
        options=list(month_options.keys()),
        index=current_month - 1,
        key="veg_nonveg_month"
    )

    selected_year, selected_month = month_options[
        selected_month_label
    ]

    # -----------------------------------------------------
    # FILTER ORDERS FOR SELECTED MONTH
    # -----------------------------------------------------

    monthly_orders = []

    for order in orders:
        order_date = parse_date(
            order.get("order_date", order.get("created_at"))
        )

        if (
            order_date
            and order_date.year == selected_year
            and order_date.month == selected_month
        ):
            monthly_orders.append(order)

    veg_sales = 0.0
    nonveg_sales = 0.0

    veg_quantity = 0
    nonveg_quantity = 0

    veg_order_count = 0
    nonveg_order_count = 0

    unclassified_count = 0

    # -----------------------------------------------------
    # CALCULATE MONTHLY SALES
    # -----------------------------------------------------

    for order in monthly_orders:

        dish_name = str(
            order.get("dish_name", "")
        ).strip().lower()

        food_type = dish_food_types.get(dish_name, "")

        quantity = int(
            as_float(order.get("quantity", 0))
        )

        order_total = get_order_total(order)

        if food_type in ("veg", "vegetarian"):

            veg_sales += order_total
            veg_quantity += quantity
            veg_order_count += 1

        elif food_type in (
            "non-veg",
            "non veg",
            "nonveg",
            "non-vegetarian",
            "nonvegetarian"
        ):

            nonveg_sales += order_total
            nonveg_quantity += quantity
            nonveg_order_count += 1

        else:
            unclassified_count += 1

    # -----------------------------------------------------
    # MONTHLY SALES CARDS
    # -----------------------------------------------------

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "🥗 Monthly Veg Sales",
            money(veg_sales),
            help=f"{veg_order_count} Veg order records"
        )

    with col2:
        st.metric(
            "🍗 Monthly Non-Veg Sales",
            money(nonveg_sales),
            help=f"{nonveg_order_count} Non-Veg order records"
        )

    with col3:
        st.metric(
            "📊 Total Sales",
            money(veg_sales + nonveg_sales)
        )

    # -----------------------------------------------------
    # MONTHLY PIE CHART
    # -----------------------------------------------------

    if veg_sales + nonveg_sales > 0:

        chart_data = pd.DataFrame({
            "Food Type": ["Veg", "Non-Veg"],
            "Sales": [veg_sales, nonveg_sales]
        })

        col1, col2 = st.columns([2, 1])

        with col1:

            fig = px.pie(
                chart_data,
                names="Food Type",
                values="Sales",
                title=f"Veg vs Non-Veg Sales — {selected_month_label}",
                hole=0.45
            )

            fig.update_traces(
                textinfo="label+percent",
                hovertemplate=(
                    "%{label}<br>"
                    "Sales: ₹%{value:,.2f}<br>"
                    "Share: %{percent}"
                    "<extra></extra>"
                )
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        with col2:

            st.metric("🥗 Veg Quantity", veg_quantity)
            st.metric("🍗 Non-Veg Quantity", nonveg_quantity)

            total_sales = veg_sales + nonveg_sales

            
    else:

        st.info(
            f"No classified sales found for {selected_month_label}."
        )

    if unclassified_count > 0:

        st.warning(
            f"{unclassified_count} order records could not be "
            "classified. Check their food_type in Menu Management."
        )

except Exception as exc:

    st.error(
        f"Could not generate monthly Veg vs Non-Veg chart: {exc}"
    )

# =========================================================
# FOOTER
# =========================================================

st.divider()

st.caption(
    "☕ CafePilot | Manage orders, payments, expenses and customers."
)
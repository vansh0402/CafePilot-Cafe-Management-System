import streamlit as st
from dishes import (
    get_dishes,
    search_dishes,
    add_dish,
    update_dish
)

st.title("🍽️ Menu Management")
st.caption("View and manage cafe menu")

st.divider()

# =========================
# ADD NEW DISH
# =========================

st.subheader("➕ Add New Dish")

col1, col2, col3, col4 = st.columns(4)

with col1:
    dish_name = st.text_input(
        "Dish Name",
        placeholder="Enter dish name"
    )

with col2:
    category = st.text_input(
        "Category",
        placeholder="e.g. Pasta, Snacks, Drinks"
    )

with col3:
    price = st.number_input(
        "Price (₹)",
        min_value=0.0,
        step=10.0
    )
with col4:
    food_type = st.selectbox(
        "Food Type",
        ["Veg", "Non-Veg"]
    )

if st.button("➕ Add Dish", use_container_width=True):

    if not dish_name.strip():
        st.error("Please enter dish name.")

    elif price <= 0:
        st.error("Please enter a valid price.")

    else:
        try:
            dish_id = add_dish(
                dish_name.strip(),
                category.strip(),
                price
            )

            st.success(
                f"Dish added successfully! Dish ID: {dish_id}"
            )

            st.rerun()

        except Exception as e:
            st.error(f"Error: {e}")


st.divider()

# =========================
# UPDATE DISH
# =========================
st.subheader("✏️ Update Dish")

all_dishes = get_dishes()

if all_dishes:

    dish_options = {
        f"{dish['dish_name']} - ₹{float(dish['price']):,.2f}":
        dish
        for dish in all_dishes
    }

    selected_dish_name = st.selectbox(
        "Select Dish",
        ["Select a dish to update"] + list(dish_options.keys())
    )

    if selected_dish_name != "Select a dish to update":

        selected_dish = dish_options[selected_dish_name]

        col1, col2, col3,col4 = st.columns(4)

        with col1:
            new_name = st.text_input(
                "Dish Name",
                value=selected_dish["dish_name"],
                key=f"update_name_{selected_dish['dish_id']}"
            )

        with col2:
            new_category = st.text_input(
                "Category",
                value=selected_dish["category"] or "",
                key=f"update_category_{selected_dish['dish_id']}"
            )

        with col3:
            new_price = st.number_input(
                "Price (₹)",
                min_value=0.0,
                value=float(selected_dish["price"]),
                step=10.0,
                key=f"update_price_{selected_dish['dish_id']}"
            )
        with col4:
            new_food_type = st.selectbox(
                "Food Type",
                ["Veg", "Non-Veg"],
                index=0 if selected_dish["food_type"] == "Veg" else 1,
                key=f"update_food_type_{selected_dish['dish_id']}"
            )

        if st.button("✏️ Update Dish", use_container_width=True):

            if not new_name.strip():
                st.error("Please enter dish name.")

            elif new_price <= 0:
                st.error("Please enter a valid price.")

            else:
                try:
                    update_dish(
                        selected_dish["dish_id"],
                        new_name.strip(),
                        new_category.strip(),
                        new_price,
                        new_food_type
                    )

                    st.success("Dish updated successfully!")
                    st.rerun()

                except Exception as e:
                    st.error(f"Error: {e}")

else:
    st.info("No dishes available.")
# =========================
# CURRENT MENU
# =========================

st.subheader("📋 Current Menu")

search_text = st.text_input(
    "🔍 Search Menu",
    placeholder="Search dish..."
)

if search_text.strip():
    dishes = search_dishes(search_text.strip())
else:
    dishes = get_dishes()

if dishes:

    for dish in dishes:

        col1, col2, col3,col4 = st.columns([4, 2, 1, 1])

        with col1:
            st.write(f"**{dish['dish_name']}**")

        with col2:
            st.write(dish["category"] or "-")

        with col3:
            st.write(f"₹{float(dish['price']):,.2f}")

        with col4:
            st.write(dish["food_type"] or "-")
        st.divider()

else:
    st.info("No dishes found.")
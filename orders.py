from Database import get_connection

def add_order(
    customer_name,
    dish_name,
    quantity,
    adjustment_amount=0,
    adjustment_type="None",
    order_type="Dine In"):
    
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    # Get dish price from dishes table
    query = """
        SELECT price
        FROM dishes
        WHERE dish_name = %s
    """

    cursor.execute(query, (dish_name,))
    dish = cursor.fetchone()

    if not dish:
        cursor.close()
        connection.close()
        return None

    unit_price = float(dish["price"])

    # Handle adjustment
    if adjustment_type == "Discount":
        adjustment_amount = -abs(adjustment_amount)

    elif adjustment_type == "Extra Charge":
        adjustment_amount = abs(adjustment_amount)

    else:
        adjustment_amount = 0

    # Calculate total
    total_amount = (unit_price * quantity) + adjustment_amount

    # Total cannot be negative
    if total_amount < 0:
        total_amount = 0

    query = """
        INSERT INTO orders
        (
            customer_name,
            dish_name,
            quantity,
            unit_price,
            adjustment_amount,
            total_amount,
            payment_status,
            order_type
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
    """

    values = (
        customer_name,
        dish_name,
        quantity,
        unit_price,
        adjustment_amount,
        total_amount,
        "Pending",
        order_type
    )

    cursor.execute(query, values)
    connection.commit()

    order_id = cursor.lastrowid

    cursor.close()
    connection.close()

    return order_id

def get_orders():
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT *
        FROM orders
        ORDER BY order_date DESC
    """

    cursor.execute(query)
    orders = cursor.fetchall()

    cursor.close()
    connection.close()

    return orders

def get_order_by_id(order_id):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT *
        FROM orders
        WHERE order_id = %s
    """

    cursor.execute(query, (order_id,))
    order = cursor.fetchone()

    cursor.close()
    connection.close()

    return order

def get_customer_orders(customer_name):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT *
        FROM orders
        WHERE customer_name = %s
        ORDER BY order_date DESC
    """

    cursor.execute(query, (customer_name,))
    orders = cursor.fetchall()

    cursor.close()
    connection.close()

    return orders
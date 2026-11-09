from Database import get_connection

def add_customer(customer_name, phone=None):
    connection = get_connection()
    cursor = connection.cursor()

    query = """
        INSERT INTO customers
        (customer_name, phone)
        VALUES (%s, %s)
    """

    values = (customer_name, phone)

    cursor.execute(query, values)
    connection.commit()

    customer_id = cursor.lastrowid

    cursor.close()
    connection.close()

    return customer_id


def get_customers():
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute("SELECT * FROM customers")

    customers = cursor.fetchall()

    cursor.close()
    connection.close()

    return customers

def search_customers(search_text):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT *
        FROM customers
        WHERE customer_name LIKE %s
           OR phone LIKE %s
    """

    search_pattern = "%" + search_text + "%"

    cursor.execute(query, (search_pattern, search_pattern))
    customers = cursor.fetchall()

    cursor.close()
    connection.close()

    return customers

def update_customer(customer_id, customer_name, phone):
    connection = get_connection()
    cursor = connection.cursor()

    query = """
        UPDATE customers
        SET customer_name = %s,
            phone = %s
        WHERE customer_id = %s
    """

    values = (customer_name, phone, customer_id)

    cursor.execute(query, values)
    connection.commit()

    cursor.close()
    connection.close()

def get_customer_balance(customer_name):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        # Check whether customer exists
        cursor.execute("""
            SELECT customer_id
            FROM customers
            WHERE customer_name = %s
        """, (customer_name,))

        customer = cursor.fetchone()

        if not customer:
            return None

        # Total advance credited
        cursor.execute("""
            SELECT COALESCE(SUM(credit_amount), 0) AS total_advance
            FROM advance_payments
            WHERE customer_name = %s
        """, (customer_name,))

        total_advance = float(
            cursor.fetchone()["total_advance"]
        )

        # Total advance used
        cursor.execute("""
            SELECT COALESCE(SUM(amount), 0) AS used_advance
            FROM payment_allocations
            WHERE customer_name = %s
              AND allocation_type = 'Advance_Used'
        """, (customer_name,))

        used_advance = float(
            cursor.fetchone()["used_advance"]
        )

        current_advance = max(
            0,
            total_advance - used_advance
        )

        # Total order amount
        cursor.execute("""
            SELECT COALESCE(SUM(total_amount), 0) AS total_orders
            FROM orders
            WHERE customer_name = %s
        """, (customer_name,))

        total_orders = float(
            cursor.fetchone()["total_orders"]
        )

        # All amounts allocated to orders,
        # including actual payments and advance used
        cursor.execute("""
            SELECT COALESCE(SUM(amount), 0) AS covered_orders
            FROM payment_allocations
            WHERE customer_name = %s
              AND allocation_type IN ('Order', 'Advance_Used')
        """, (customer_name,))

        covered_orders = float(
            cursor.fetchone()["covered_orders"]
        )

        pending_udhar = max(
            0,
            total_orders - covered_orders
        )

        return {
            "advance": current_advance,
            "udhar": pending_udhar
        }

    finally:
        cursor.close()
        connection.close()
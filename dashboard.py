from Database import get_connection


def get_today_sales():
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT COALESCE(SUM(total_amount), 0) AS today_sales
        FROM orders
        WHERE DATE(order_date) = CURDATE()
          AND payment_status = 'Paid'
    """

    cursor.execute(query)
    result = cursor.fetchone()

    cursor.close()
    connection.close()

    return float(result["today_sales"])


def get_today_orders():
    connection = get_connection()
    cursor = connection.cursor()

    query = """
        SELECT COUNT(*) 
        FROM orders
        WHERE DATE(order_date) = CURDATE()
    """

    cursor.execute(query)
    result = cursor.fetchone()

    cursor.close()
    connection.close()

    return result[0]


def get_total_udhar():
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT COALESCE(
            SUM(
                o.total_amount -
                COALESCE(
                    (
                        SELECT SUM(pa.amount)
                        FROM payment_allocations pa
                        WHERE pa.order_id = o.order_id
                        AND pa.allocation_type IN ('Order', 'Advance_Used')
                    ), 0
                )
            ), 0
        ) AS total_udhar
        FROM orders o
    """

    cursor.execute(query)
    result = cursor.fetchone()

    cursor.close()
    connection.close()

    return float(result["total_udhar"])


def get_total_advance():
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT COALESCE(SUM(credit_amount), 0) AS total_advance
        FROM advance_payments
    """

    cursor.execute(query)
    result = cursor.fetchone()

    cursor.close()
    connection.close()

    return float(result["total_advance"])


def get_recent_orders(limit=10):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT *
        FROM orders
        ORDER BY order_date DESC
        LIMIT %s
    """

    cursor.execute(query, (limit,))
    orders = cursor.fetchall()

    cursor.close()
    connection.close()

    return orders
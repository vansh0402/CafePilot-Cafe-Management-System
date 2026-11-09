from Database import get_connection


def add_expense(description, rate, quantity, payment_method, notes=""):
    connection = get_connection()
    cursor = connection.cursor()

    total_amount = float(rate) * float(quantity)

    query = """
        INSERT INTO expenses
        (description, rate, quantity, total_amount, payment_method, notes)
        VALUES (%s, %s, %s, %s, %s, %s)
    """

    values = (
        description,
        rate,
        quantity,
        total_amount,
        payment_method,
        notes
    )

    cursor.execute(query, values)
    connection.commit()

    expense_id = cursor.lastrowid

    cursor.close()
    connection.close()

    return expense_id


def get_expenses():
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT *
        FROM expenses
        ORDER BY expense_date DESC
    """

    cursor.execute(query)
    expenses = cursor.fetchall()

    cursor.close()
    connection.close()

    return expenses


def get_today_expenses():
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT COALESCE(SUM(total_amount), 0) AS total_expenses
        FROM expenses
        WHERE DATE(expense_date) = CURDATE()
    """

    cursor.execute(query)
    result = cursor.fetchone()

    cursor.close()
    connection.close()

    return float(result["total_expenses"])
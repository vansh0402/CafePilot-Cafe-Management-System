from Database import get_connection

def get_dishes():
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute("SELECT * FROM dishes")

    dishes = cursor.fetchall()

    cursor.close()
    connection.close()

    return dishes

def search_dishes(search_text):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    search_text = search_text.strip()

    # Make user search flexible
    search_pattern = "%" + search_text.replace(" ", "%") + "%"

    query = """
        SELECT dish_id, dish_name, category, price, food_type
        FROM dishes
        WHERE REPLACE(dish_name, '_', ' ') LIKE %s
        ORDER BY dish_name
    """

    cursor.execute(query, (search_pattern,))
    dishes = cursor.fetchall()

    cursor.close()
    connection.close()

    return dishes

def get_dish_by_name(dish_name):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT dish_id, dish_name, category, price, food_type
        FROM dishes
        WHERE dish_name = %s
    """

    cursor.execute(query, (dish_name,))
    dish = cursor.fetchone()

    cursor.close()
    connection.close()

    return dish

def add_dish(dish_name, category, price, food_type):
    connection = get_connection()
    cursor = connection.cursor()

    query = """
        INSERT INTO dishes
        (dish_name, category, price,food_type)
        VALUES (%s, %s, %s, %s)
    """

    values = (dish_name, category, price, food_type)

    cursor.execute(query, values)
    connection.commit()

    dish_id = cursor.lastrowid

    cursor.close()
    connection.close()

    return dish_id

def update_dish(dish_id, dish_name, category, price, food_type):
    connection = get_connection()
    cursor = connection.cursor()

    query = """
        UPDATE dishes
        SET dish_name = %s,
            category = %s,
            price = %s,
            food_type = %s
        WHERE dish_id = %s
    """

    values = (
        dish_name,
        category,
        price,
        food_type,
        dish_id
    )

    cursor.execute(query, values)
    connection.commit()

    cursor.close()
    connection.close()

    return True
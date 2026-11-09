from Database import get_connection


# =========================================================
# CUSTOMER FINANCIAL SUMMARY
# =========================================================

def get_customer_financials(customer_name):

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:

        # -----------------------------
        # Total Advance Created
        # -----------------------------

        cursor.execute("""
            SELECT COALESCE(SUM(credit_amount), 0) AS total_advance
            FROM advance_payments
            WHERE customer_name = %s
        """, (customer_name,))

        total_advance = float(
            cursor.fetchone()["total_advance"]
        )

        # -----------------------------
        # Advance Used
        # -----------------------------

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

        # -----------------------------
        # Pending Orders
        # -----------------------------

        cursor.execute("""
            SELECT
                o.order_id,
                o.total_amount,
                o.order_date,
                COALESCE(
                    (
                        SELECT SUM(pa.amount)
                        FROM payment_allocations pa
                        WHERE pa.order_id = o.order_id
                          AND pa.allocation_type IN
                              ('Order', 'Advance_Used')
                    ),
                    0
                ) AS covered_amount
            FROM orders o
            WHERE o.customer_name = %s
            ORDER BY o.order_date ASC, o.order_id ASC
        """, (customer_name,))

        orders = cursor.fetchall()

        pending_payment = 0

        for order in orders:

            outstanding = (
                float(order["total_amount"])
                - float(order["covered_amount"])
            )

            if outstanding > 0:
                pending_payment += outstanding

        net_balance = current_advance - pending_payment

        return {
            "advance": current_advance,
            "pending": pending_payment,
            "net": net_balance
        }

    finally:
        cursor.close()
        connection.close()


# =========================================================
# RECEIVE CUSTOMER PAYMENT
# =========================================================

def receive_customer_payment(
    customer_name,
    amount,
    payment_method,
    bonus_amount=0,
    notes=""
):

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:

        connection.start_transaction()

        amount = max(0, float(amount))
        bonus_amount = max(0, float(bonus_amount))

        if amount <= 0:
            connection.rollback()

            return {
                "success": False,
                "message": "Payment amount must be greater than 0."
            }

        if bonus_amount > 0 and amount <= 0:
            connection.rollback()

            return {
                "success": False,
                "message": "Bonus requires an actual payment."
            }

        # -------------------------------------------------
        # 1. Create Payment Record
        # -------------------------------------------------

        cursor.execute("""
            INSERT INTO payments
            (
                customer_name,
                amount,
                payment_method,
                notes
            )
            VALUES (%s, %s, %s, %s)
        """, (
            customer_name,
            amount,
            payment_method,
            notes
        ))

        payment_id = cursor.lastrowid

        remaining_payment = amount
        total_udhar_cleared = 0

        # -------------------------------------------------
        # 2. Get Pending Orders - Oldest First
        # -------------------------------------------------

        cursor.execute("""
            SELECT
                o.order_id,
                o.total_amount,
                o.order_date,
                COALESCE(
                    (
                        SELECT SUM(pa.amount)
                        FROM payment_allocations pa
                        WHERE pa.order_id = o.order_id
                          AND pa.allocation_type IN
                              ('Order', 'Advance_Used')
                    ),
                    0
                ) AS covered_amount
            FROM orders o
            WHERE o.customer_name = %s
            ORDER BY o.order_date ASC, o.order_id ASC
        """, (customer_name,))

        orders = cursor.fetchall()

        # -------------------------------------------------
        # 3. Clear Existing Pending Orders First
        # -------------------------------------------------

        for order in orders:

            if remaining_payment <= 0:
                break

            order_total = float(order["total_amount"])
            covered_amount = float(order["covered_amount"])

            outstanding = max(
                0,
                order_total - covered_amount
            )

            if outstanding <= 0:
                continue

            payment_for_order = min(
                remaining_payment,
                outstanding
            )

            cursor.execute("""
                INSERT INTO payment_allocations
                (
                    payment_id,
                    customer_name,
                    allocation_type,
                    order_id,
                    amount,
                    notes
                )
                VALUES
                (%s, %s, 'Order', %s, %s, %s)
            """, (
                payment_id,
                customer_name,
                order["order_id"],
                payment_for_order,
                "Payment received against pending order"
            ))

            remaining_payment -= payment_for_order
            total_udhar_cleared += payment_for_order

            # Recalculate order status
            new_covered = covered_amount + payment_for_order

            if new_covered >= order_total:
                status = "Paid"
            else:
                status = "Partial"

            cursor.execute("""
                UPDATE orders
                SET payment_status = %s
                WHERE order_id = %s
            """, (
                status,
                order["order_id"]
            ))

        # -------------------------------------------------
        # 4. Remaining Payment → Advance
        # -------------------------------------------------

        actual_advance = max(
            0,
            remaining_payment
        )

        new_advance = actual_advance + bonus_amount

        if new_advance > 0:

            cursor.execute("""
                INSERT INTO advance_payments
                (
                    payment_id,
                    customer_name,
                    paid_amount,
                    bonus_amount,
                    credit_amount
                )
                VALUES
                (%s, %s, %s, %s, %s)
            """, (
                payment_id,
                customer_name,
                actual_advance,
                bonus_amount,
                new_advance
            ))

            cursor.execute("""
                INSERT INTO payment_allocations
                (
                    payment_id,
                    customer_name,
                    allocation_type,
                    order_id,
                    amount,
                    notes
                )
                VALUES
                (%s, %s, 'Advance', NULL, %s, %s)
            """, (
                payment_id,
                customer_name,
                new_advance,
                "Remaining payment + owner bonus"
            ))

        # -------------------------------------------------
        # 5. Final Financial Position
        # -------------------------------------------------

        connection.commit()

        financials = get_customer_financials(
            customer_name
        )

        return {
            "success": True,
            "payment_id": payment_id,
            "paid_amount": amount,
            "udhar_cleared": total_udhar_cleared,
            "actual_advance": actual_advance,
            "bonus_amount": bonus_amount,
            "new_advance": new_advance,
            "current_advance": financials["advance"],
            "pending": financials["pending"],
            "net": financials["net"]
        }

    except Exception as e:

        connection.rollback()

        return {
            "success": False,
            "message": str(e)
        }

    finally:

        cursor.close()
        connection.close()


# =========================================================
# PROCESS ORDER PAYMENT / CHECKOUTc
# =========================================================

def process_order_payment(
    order_id,
    payment_method,
    paid_amount=0,
    bonus_amount=0,
    notes=""
):
    """Checkout an order, then use any excess cash to clear older udhar.

    Allocation priority:
      1. Existing advance toward the checkout order.
      2. Cash received toward the checkout order.
      3. Any remaining cash toward other pending orders, oldest first.
      4. Only the leftover amount becomes new advance.
    """
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        connection.start_transaction()
        paid_amount = max(0.0, float(paid_amount or 0))
        bonus_amount = max(0.0, float(bonus_amount or 0))

        cursor.execute(
            "SELECT * FROM orders WHERE order_id = %s FOR UPDATE",
            (order_id,)
        )
        order = cursor.fetchone()
        if not order:
            connection.rollback()
            return {"success": False, "message": "Order not found."}

        customer_name = order["customer_name"]
        order_total = float(order["total_amount"] or 0)

        # Calculate how much of this order is already covered.
        cursor.execute("""
            SELECT COALESCE(SUM(amount), 0) AS covered
            FROM payment_allocations
            WHERE order_id = %s
              AND allocation_type IN ('Order', 'Advance_Used')
        """, (order_id,))
        covered_amount = float(cursor.fetchone()["covered"] or 0)
        remaining_order = max(0.0, order_total - covered_amount)

        # Current advance balance.
        cursor.execute("""
            SELECT COALESCE(SUM(credit_amount), 0) AS total_advance
            FROM advance_payments
            WHERE customer_name = %s
        """, (customer_name,))
        total_advance = float(cursor.fetchone()["total_advance"] or 0)

        cursor.execute("""
            SELECT COALESCE(SUM(amount), 0) AS used_advance
            FROM payment_allocations
            WHERE customer_name = %s AND allocation_type = 'Advance_Used'
        """, (customer_name,))
        used_advance = float(cursor.fetchone()["used_advance"] or 0)
        current_advance = max(0.0, total_advance - used_advance)

        payment_id = None
        if paid_amount > 0:
            cursor.execute("""
                INSERT INTO payments (customer_name, amount, payment_method, notes)
                VALUES (%s, %s, %s, %s)
            """, (customer_name, paid_amount, payment_method, notes))
            payment_id = cursor.lastrowid

        # 1. Apply existing advance to the current checkout order.
        advance_used = min(current_advance, remaining_order)
        if advance_used > 0:
            cursor.execute("""
                INSERT INTO payment_allocations
                    (payment_id, customer_name, allocation_type, order_id, amount, notes)
                VALUES (%s, %s, 'Advance_Used', %s, %s, %s)
            """, (payment_id, customer_name, order_id, advance_used,
                  "Existing advance used for checkout order"))

        remaining_after_advance = max(0.0, remaining_order - advance_used)

        # 2. Apply received cash to the current order.
        payment_for_order = min(paid_amount, remaining_after_advance)
        if payment_for_order > 0:
            cursor.execute("""
                INSERT INTO payment_allocations
                    (payment_id, customer_name, allocation_type, order_id, amount, notes)
                VALUES (%s, %s, 'Order', %s, %s, %s)
            """, (payment_id, customer_name, order_id, payment_for_order,
                  "Payment received for checkout order"))

        remaining_cash = max(0.0, paid_amount - payment_for_order)

        # 3. Any cash left after checkout clears other customer orders oldest first.
        # Lock the customer's order rows to avoid two simultaneous checkouts allocating
        # the same outstanding balance.
        cursor.execute("""
            SELECT o.order_id, o.total_amount,
                   COALESCE((
                       SELECT SUM(pa.amount)
                       FROM payment_allocations pa
                       WHERE pa.order_id = o.order_id
                         AND pa.allocation_type IN ('Order', 'Advance_Used')
                   ), 0) AS covered_amount
            FROM orders o
            WHERE o.customer_name = %s AND o.order_id <> %s
            ORDER BY o.order_date ASC, o.order_id ASC
            FOR UPDATE
        """, (customer_name, order_id))
        other_orders = cursor.fetchall()
        udhar_cleared = 0.0

        for old_order in other_orders:
            if remaining_cash <= 0:
                break
            old_total = float(old_order["total_amount"] or 0)
            old_covered = float(old_order["covered_amount"] or 0)
            old_outstanding = max(0.0, old_total - old_covered)
            if old_outstanding <= 0:
                continue

            allocation = min(remaining_cash, old_outstanding)
            cursor.execute("""
                INSERT INTO payment_allocations
                    (payment_id, customer_name, allocation_type, order_id, amount, notes)
                VALUES (%s, %s, 'Order', %s, %s, %s)
            """, (payment_id, customer_name, old_order["order_id"], allocation,
                  "Excess checkout payment applied to older pending order"))
            remaining_cash -= allocation
            udhar_cleared += allocation
            new_covered = old_covered + allocation
            old_status = "Paid" if new_covered >= old_total else "Partial"
            cursor.execute("UPDATE orders SET payment_status = %s WHERE order_id = %s",
                           (old_status, old_order["order_id"]))

        # 4. Only cash still left after all pending orders becomes advance.
        new_advance = remaining_cash + bonus_amount
        if bonus_amount > 0 and paid_amount <= 0:
            connection.rollback()
            return {"success": False, "message": "Bonus requires an actual payment."}

        if new_advance > 0:
            cursor.execute("""
                INSERT INTO advance_payments
                    (payment_id, customer_name, paid_amount, bonus_amount, credit_amount)
                VALUES (%s, %s, %s, %s, %s)
            """, (payment_id, customer_name, remaining_cash, bonus_amount, new_advance))
            cursor.execute("""
                INSERT INTO payment_allocations
                    (payment_id, customer_name, allocation_type, order_id, amount, notes)
                VALUES (%s, %s, 'Advance', NULL, %s, %s)
            """, (payment_id, customer_name, new_advance,
                  "Cash remaining after pending orders + owner bonus"))

        # Update checkout order status using its actual allocations.
        total_covered = covered_amount + advance_used + payment_for_order
        outstanding = max(0.0, order_total - total_covered)
        status = "Paid" if outstanding <= 0 else ("Partial" if total_covered > 0 else "Udhar")
        cursor.execute("UPDATE orders SET payment_status = %s WHERE order_id = %s",
                       (status, order_id))

        connection.commit()
        financials = get_customer_financials(customer_name)
        return {
            "success": True,
            "order_id": order_id,
            "order_total": order_total,
            "advance_used": advance_used,
            "paid_amount": paid_amount,
            "payment_for_order": payment_for_order,
            "udhar_cleared": udhar_cleared,
            "extra_payment": remaining_cash,
            "bonus_amount": bonus_amount,
            "new_advance": new_advance,
            "outstanding": outstanding,
            "payment_status": status,
            "current_advance": financials["advance"],
            "pending": financials["pending"],
            "net": financials["net"]
        }

    except Exception as e:
        connection.rollback()
        return {"success": False, "message": str(e)}
    finally:
        cursor.close()
        connection.close()


# =========================================================
# PAYMENT HISTORY
# =========================================================

def get_payment_history():

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:

        cursor.execute("""
            SELECT
                payment_id,
                customer_name,
                amount,
                payment_method,
                payment_date,
                notes
            FROM payments
            ORDER BY payment_date DESC, payment_id DESC
        """)

        return cursor.fetchall()

    finally:

        cursor.close()
        connection.close()
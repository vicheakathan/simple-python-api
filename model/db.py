from binascii import Error
from dataclasses import dataclass
from datetime import date, timedelta
import os
from typing import Any, Dict, List, Tuple
import uuid
import mysql.connector
from dotenv import load_dotenv
from dateutil.relativedelta import relativedelta

load_dotenv()

@dataclass
class Response:
    status: bool
    message: str
    data: Any
    
def get_db_connection():
    db_host = os.getenv("DB_HOST")
    db_user = os.getenv("DB_USER")
    db_password = os.getenv("DB_PASSWORD")
    db_database = os.getenv("DB_DATABASE")

    try:
        conn = mysql.connector.connect(
            host=db_host,
            user=db_user,
            password=db_password,
            database=db_database
        )
        cursor = conn.cursor(dictionary=True)
        return conn, cursor
    except mysql.connector.Error as err:
        return None, None
    
def db_get_data_v2(table_name: str, id_column: str = None, record_id: str = None):
    """
    Dynamically fetches data from a specified table and returns a status, message, and data.
    
    Returns:
        tuple: (status, message, data)
               - status (bool): True for success, False for failure.
               - message (str): A descriptive message about the operation's outcome.
               - data (list): A list of dictionaries with the fetched records.
    """
    conn, cursor = get_db_connection()
    
    if not conn:
        return Response(status=False, message="❌ Database connection failed.", data=None)

    try:
        if record_id:
            sql = f"SELECT * FROM {table_name} WHERE {id_column} = %s"
            cursor.execute(sql, (record_id,))
            record = cursor.fetchone()

            if record:
                return Response(status=True, message=f"✅ Query successful. Found record for '{record_id}'.", data=[record])
            else:
                return Response(status=True, message=f"⚠️ No record found with ID '{record_id}'.", data=None)
        else:
            sql = f"SELECT * FROM {table_name}"
            cursor.execute(sql)
            records = cursor.fetchall()
            message = f"✅ Query successful. Found {len(records)} records in '{table_name}'."

            return Response(status=True, message=message, data=records)

    except mysql.connector.Error as e:
        return False, f"❌ Database error: {e}", []

    except Exception as e:
        return Response(status=False, message=f"❌ Database error: {e}", data=None)
    finally:
        if conn and conn.is_connected():
            cursor.close()
            conn.close()

def db_get_data(table_name: str, id_column: str = None, record_id: str = None):
    """
    Dynamically fetches data from a specified table.
    
    Args:
        table_name (str): The name of the table.
        id_column (str): The name of the primary key column (e.g., 'customer_id').
        record_id (str): The ID of the specific record to retrieve. If None, all records are returned.
        
    Returns:
        list: A list of dictionaries representing the fetched records, or an empty list on failure.
    """
    conn, cursor = get_db_connection()
    
    if not conn:
        print("❌ Database connection failed.")
        return []

    try:
        if record_id:
            sql = f"SELECT * FROM {table_name} WHERE {id_column} = %s"
            cursor.execute(sql, (record_id,))
            record = cursor.fetchone()
            if record:
                return [record]
            else:
                return []
        else:
            sql = f"SELECT * FROM {table_name}"
            cursor.execute(sql)
            records = cursor.fetchall()
            if records:
                print(f"✅ Database query successful. Found {len(records)} records in '{table_name}'.")
            else:
                print(f"⚠️ Query successful, but no records found in '{table_name}'.")
            return records

    except mysql.connector.Error as e:
        print(f"❌ Database error: {e}")
        return []

    finally:
        if conn and conn.is_connected():
            cursor.close()
            conn.close()

def db_insert_data(table_name: str, instance):
    """
    Dynamically inserts data from a class instance into a specified table.
    The instance's attributes must match the database column names.
    Returns a tuple (bool, str) indicating success/failure and a message.
    """
    conn, cursor = get_db_connection()
    if not conn:
        return Response(status=False, message="❌ Database connection failed.", data=None)

    try:
        data_dict = instance.__dict__
        data_dict = {key: value for key, value in data_dict.items() if not key.startswith('_')}

        columns = ", ".join(data_dict.keys())
        placeholders = ", ".join(["%s"] * len(data_dict))
        values = tuple(data_dict.values())
        
        sql = f"INSERT INTO {table_name} ({columns}) VALUES ({placeholders})"
        
        cursor.execute(sql, values)
        conn.commit()
        
        return Response(status=True, message=f"Data inserted successfully.", data=None)
    
    except mysql.connector.Error as e:
        conn.rollback()
        return Response(status=False, message=f"❌ Database insertion failed: {e}", data=None)
        
    finally:
        if conn and conn.is_connected():
            cursor.close()
            conn.close()

def db_update_data(table_name: str, instance, id_column: str, record_id: str):
    """
    Dynamically updates a record in a specified table.
    
    Args:
        table_name (str): The name of the table.
        instance: The class instance (or object) with the updated data.
        id_column (str): The name of the primary key column.
        record_id (str): The ID of the record to update.
        
    Returns:
        bool: True if the update was successful, False otherwise.
    """

    conn, cursor = get_db_connection()
    if not conn:
        return False

    try:
        data_dict = instance.__dict__
        data_dict = {key: value for key, value in data_dict.items() if not key.startswith('_') and key != id_column}

        set_clauses = ", ".join([f"{key} = %s" for key in data_dict.keys()])
        values = tuple(data_dict.values()) + (record_id,)

        sql = f"UPDATE {table_name} SET {set_clauses} WHERE {id_column} = %s"
        
        cursor.execute(sql, values)
        conn.commit()
        return cursor.rowcount > 0

    except mysql.connector.Error as e:
        conn.rollback()
        return False

    finally:
        if conn and conn.is_connected():
            cursor.close()
            conn.close()

def db_delete_data(table_name: str, id_column: str, record_id: str):
    """
    Deletes a record from a specified table.
    
    Args:
        table_name (str): The name of the table.
        id_column (str): The name of the primary key column.
        record_id (str): The ID of the record to delete.
        
    Returns:
        bool: True if a record was deleted, False otherwise.
    """

    conn, cursor = get_db_connection()
    if not conn:
        return False

    try:
        sql = f"DELETE FROM {table_name} WHERE {id_column} = %s"
        cursor.execute(sql, (record_id,))
        conn.commit()
        return cursor.rowcount > 0

    except mysql.connector.Error as e:
        conn.rollback()
        return False

    finally:
        if conn and conn.is_connected():
            cursor.close()
            conn.close()

def db_get_all_sale(start_date: str, end_date: str, customer: str):
    conn, cursor = get_db_connection()
    if not conn:
        return []

    try:
        sql_sales = "SELECT * FROM sales"

        if start_date and end_date:
            # sql_sales = f"SELECT * FROM sales WHERE date BETWEEN '{start_date}' AND '{end_date}'"
            sql_sales = f"SELECT * FROM sales WHERE date LIKE '%{start_date}%' OR date LIKE '%{end_date}%' GROUP BY date"

        cursor.execute(sql_sales)
        all_sales = cursor.fetchall()
        
        if not all_sales:
            return []

        full_sales_list = []
        for sale_record in all_sales:
            sale_id = sale_record['id']

            sql_customer = "SELECT * FROM customers WHERE id = %s"
            cursor.execute(sql_customer, (sale_record['customer_id'],))
            customer_record = cursor.fetchone()

            sql_items = "SELECT * FROM items WHERE sale_id = %s"
            cursor.execute(sql_items, (sale_id,))
            items_records = cursor.fetchall()
            
            sql_payment = "SELECT * FROM payments WHERE sale_id = %s"
            cursor.execute(sql_payment, (sale_id,))
            payment_record = cursor.fetchone()

            full_sale = {
                "id": sale_id,
                "date": str(sale_record['date']),
                "item_name": sale_record['item_name'],
                "price": float(sale_record['price']),
                "quantity": int(sale_record['quantity']),
                "customer_id": sale_record['customer_id'],
                "customer": customer_record,
                "items": items_records,
                "payment": payment_record
            }

            full_sales_list.append(full_sale)

        return full_sales_list

    except mysql.connector.Error as e:
        print(f"❌ Database error fetching all sales: {e}")
        return []
        
    except Exception as e:
        # A broader catch-all for any other unexpected errors
        print(f"❌ An unexpected error occurred: {e}")
        return []

    finally:
        # This block always runs, ensuring resources are cleaned up
        if conn and conn.is_connected():
            cursor.close()
            conn.close()

def db_get_data_everyday_of_the_month(get_month: int = 0):
    conn, cursor = get_db_connection()
    
    if not conn:
        return Response(status=False, message="❌ Database connection failed.", data=None)

    try:
        first_day_of_current_month = date.today().replace(day=1)
        start_the_day_of_month = first_day_of_current_month - relativedelta(months=get_month)
        end_the_day_of_month = start_the_day_of_month + relativedelta(months=1) - relativedelta(days=0)
        
        sql_query = f"""
            SELECT
                DATE_FORMAT(date, '%Y-%m-%d') AS sale_date,
                SUM(price) AS total_sales
            FROM
                sales
            WHERE
                date BETWEEN '{start_the_day_of_month}' AND '{end_the_day_of_month}'
            GROUP BY
                sale_date
            ORDER BY
                sale_date;
        """

        cursor.execute(sql_query)
        record = cursor.fetchall()

        return Response(status=True, message="Record...", data=record)

    except mysql.connector.Error as e:
        return Response(status=False, message=f"❌ Database error: {e}", data=[])
    except Exception as e:
        return Response(status=False, message=f"❌ Database error: {e}", data=[])
    finally:
        if conn and conn.is_connected():
            cursor.close()
            conn.close()

def db_get_data_every_month_of_the_year():
    conn, cursor = get_db_connection()
    
    if not conn:
        return Response(status=False, message="❌ Database connection failed.", data=None)

    try:
        first_day_of_current_month = date.today().replace(day=1)
        start_the_day_of_month = first_day_of_current_month - relativedelta(months=0)
        end_the_day_of_month = start_the_day_of_month + relativedelta(months=1) - relativedelta(days=0)
        
        sql_query = """
            SELECT
                DATE_FORMAT(date, '%Y-%m') AS sale_month,
                SUM(price) AS total_sales
            FROM
                sales
            WHERE
                YEAR(date) = YEAR(CURDATE())
            GROUP BY
                sale_month
            ORDER BY
                sale_month;
        """


        cursor.execute(sql_query)
        record = cursor.fetchall()

        return Response(status=True, message="Record...", data=record)

    except mysql.connector.Error as e:
        return Response(status=False, message=f"❌ Database error: {e}", data=[])
    except Exception as e:
        return Response(status=False, message=f"❌ Database error: {e}", data=[])
    finally:
        if conn and conn.is_connected():
            cursor.close()
            conn.close()




def select_data(table_name: str, column: str, ids: List[Any]) -> List[Dict]:
    """
    Selects multiple rows from a table using a list of IDs.
    """
    conn, cursor = get_db_connection()
    
    if not conn:
        return Response(status=False, message="❌ Database connection failed.", data=None)
    
    if not ids:
        return []
    
    placeholders = ', '.join(['%s'] * len(ids))
    query = f"SELECT id, stock_quantity FROM {table_name} WHERE {column} IN ({placeholders})"

    try:
        cursor.execute(query, tuple(ids))
        rows = cursor.fetchall()

        columns = [desc[0] for desc in cursor.description]
        data = [dict(zip(columns, row)) for row in rows]

        return rows
    except mysql.connector.Error as err:
        print(f"Database SELECT error: {err}")
        return []

def bulk_update(cursor: mysql.connector.cursor, updates: List[Tuple], query_template: str) -> None:
    """
    Performs a bulk update operation.
    """
    
    try:
        cursor.executemany(query_template, updates)
    except mysql.connector.Error as err:
        raise Exception(f"Database BULK UPDATE error: {err}")

def bulk_insert(cursor: mysql.connector.cursor,  data: List[Tuple], query_template: str) -> None:
    """
    Performs a bulk insert operation.
    """
    try:
        cursor.executemany(query_template, data)
    except mysql.connector.Error as err:
        raise Exception(f"Database BULK INSERT error: {err}")

def process_bulk_sale_transaction(
    stock_updates: List[Tuple],
    sales_data: List[Tuple],
    items_data: List[Tuple],
    payments_data: List[Tuple]
) -> None:
    """
    Executes a single, atomic transaction for bulk sales data.
    All operations are part of the same transaction.
    """
    conn, cursor = get_db_connection()
    
    if not conn:
        return Response(status=False, message="❌ Database connection failed.", data=None)
    
    try:
        conn.start_transaction()
        
        update_query = "UPDATE products SET stock_quantity = stock_quantity - %s WHERE id = %s"
        sales_query = "INSERT INTO sales (id, date, item_name, price, customer_id, quantity) VALUES (%s, %s, %s, %s, %s, %s)"
        items_query = "INSERT INTO items (id, sale_id, unit_price, quantity, product_id) VALUES (%s, %s, %s, %s, %s)"
        payments_query = "INSERT INTO payments (id, payment_method, amount, sale_id) VALUES (%s, %s, %s, %s)"

        # cursor.executemany(stock_updates, update_query)
        bulk_update(cursor, stock_updates, update_query)
        bulk_insert(cursor, sales_data, sales_query)
        bulk_insert(cursor, items_data, items_query)
        bulk_insert(cursor, payments_data, payments_query)
        # cursor.executemany(sales_query, sales_data)
        # cursor.executemany(items_query, items_data)
        # cursor.executemany(payments_query, payments_data)
        
        conn.commit()

    except Exception as e:
        conn.rollback()
        raise e
    
def batch_insert_transaction(transactions_to_insert, payments_to_insert, items_to_insert):
    conn, cursor = get_db_connection()
    
    if not conn:
        return Response(status=False, message="❌ Database connection failed.", data=None)

    try:
        cursor = conn.cursor()

        cursor.executemany("""
            INSERT INTO transactions (id, date, item_name, price, customer_id)
            VALUES (?, ?, ?, ?, ?)
        """, transactions_to_insert)

        cursor.executemany("""
            INSERT INTO payments (transaction_id, payment_method, amount)
            VALUES (?, ?, ?)
        """, payments_to_insert)

        cursor.executemany("""
            INSERT INTO items (sale_id, unit_price, quantity, product_id, transaction_id)
            VALUES (?, ?, ?, ?, ?)
        """, items_to_insert)

        conn.commit()
        print("========================")
    except Exception as e:
        return Response(status=False, message=f"❌ Database error: {e}", data=[])
    finally:
        if conn and conn.is_connected():
            cursor.close()
            conn.close()
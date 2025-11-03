import sqlite3
import threading
from queue import Queue
from datetime import datetime
from core import logger, format_string
from exceptions.exceptions import DatabaseTableCreateError


# helper date conversion
def to_sqlite_date(dt):
    return dt.strftime("%Y-%m-%d")

class ConnectionPool:
    """
    Manages multiple connections for multi-threading and multi-user access
    """
    def __init__(self, db_name, size=5):
        """
        Initialize connection pool
        :param db_name: Database name
        :param size: Max connections
        """
        self.pool = Queue(maxsize=size)
        for _ in range(size):
            conn = sqlite3.connect(db_name, check_same_thread=False)
            self.pool.put(conn)

    def get_connection(self):
        return self.pool.get()

    def release_connection(self, conn):
        self.pool.put(conn)


class CommonCoreDatabase:
    _instance = None
    _lock = threading.Lock()  # Ensures thread safety
    _pool:ConnectionPool = None  # type: ignore # Connection pool
    connection = None

    def __new__(cls, dbname="financetracking.db", pool_size=10):
        """ Implement Singleton with thread safety """
        with cls._lock:
            if cls._instance is None:
                cls._instance = super(CommonCoreDatabase, cls).__new__(cls)
                cls._instance._pool = ConnectionPool(dbname, pool_size)  # Initialize connection pool
        return cls._instance

    def set_connection(self):
        """ Fetch a connection from the pool """
        self.connection = self._pool.get_connection()

    def release_connection(self):
        """ Return connection back to pool """
        if self.connection:
            self._pool.release_connection(self.connection)

    def create_table(self, statement=""):
        """ Creates a table ensuring proper transaction handling """
        if not self.connection:
            self.set_connection()

        try:
            with self.connection: # type: ignore
                self.connection.execute(statement) # type: ignore
                return True, ""
        except sqlite3.Error as e:
            logger.error(f"CORE DATABASE: Error creating table {e}")
            return False, e

    def insert_data(self, statement, data: list):
        """ Efficient bulk insertion with executemany """
        if not self.connection:
            self.set_connection()

        try:
            with self.connection: # type: ignore
                self.connection.executemany(statement, data) # type: ignore
        except sqlite3.Error as e:
            logger.warning(f"CORE DATABASE: Insert error {e}")
            raise e

    def get_data(self, table):
        """ Retrieves data safely using parameterized queries """
        if not self.connection:
            self.set_connection()

        try:
            formatted = format_string(table)
            with self.connection: # type: ignore
                cursor = self.connection.cursor() # type: ignore
                cursor.execute(f"SELECT * FROM {formatted}")
                data = cursor.fetchall()
            return True, data
        except sqlite3.Error as e:
            logger.error(f"CORE DATABASE: Error fetching data {e}")
            return False, e

    def get_data_sql(self, statement, params=None, fetch_one=False):
        """
        Use custom SQL query
        :param statement: SQL query
        :param params: SQL parameters
        :param fetch_one: Whether to fetch on or all
        :return:
        """
        if not self.connection:
            self.set_connection()

        try:
            with self.connection:
                cursor = self.connection.cursor()
                cursor.execute(statement, params or ())
                data = cursor.fetchall() if not fetch_one else cursor.fetchone()
                return True, data
            
        except Exception as e:
            return False, e

    def close_all_connections(self):
        """ Closes all database connections safely """
        while not self._pool.pool.empty():
            conn = self._pool.pool.get()
            conn.close()


class FinanceTrackingDatabase:
    _instance = None

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super().__new__(cls)

        return cls._instance

    def __init__(self, db_name="finance_tracking.db"):
        if not hasattr(self, "initialized"):
            self._core_db = CommonCoreDatabase(dbname=db_name)
            self._core_db.set_connection()
            self.__init_tables()
            self.initialized = True

    def __init_tables(self):
        """
        Initialize tables
        :return:
        """
        '''["Transaction ID", "Recipient", "Wallet ID",
                              "Amount", "Date", "Category", "Description"]
        '''
        transactions_table_statement = """
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT, transaction_id VARCHAR(100) UNIQUE,
            wallet_id VARCHAR(100), recipient VARCHAR(100), amount DOUBLE, category VARCHAR(50),
            date DATETIME, description TEXT, created_at DATETIME DEFAULT CURRENT_DATE 
        )
        """

        ok, err = self._core_db.create_table(transactions_table_statement)
        if not ok:
            raise DatabaseTableCreateError(f"Error creating table: {err}")

    def add_transaction(self, transaction_id:str, wallet_id:str, recipient:str, amount:float,
                        category:str, date:datetime, description:str):
        """
        :param transaction_id:
        :param wallet_id:
        :param recipient:
        :param amount:
        :param category:
        :param date:
        :param description:
        :return:
        """

        if not len(transaction_id) <= 100 or not len(wallet_id) <= 100 or not len(recipient) <= 100 or not len(category) <= 50:
            raise ValueError(f"Make sure values' lengths do not exceed the set limit: (transaction_id, wallet_id, recipient ) <= 100 category <= 50")

        data = [[transaction_id, wallet_id, recipient, amount, category, date, description]]
        self.add_transactions(data)

    def add_transactions(self, data:list):
        """
        Add bulk transaction data
        :param data:
        :return:
        """
        statement = """
                INSERT INTO transactions (transaction_id, wallet_id, recipient, amount, category, date, description)
                VALUES (?,?,?,?,?,?,?)
                """
        self._core_db.insert_data(statement, data)

    def get_transactions(self, limit=None):
        """
        :param limit:
        :return:
        """

        ok, data = self._core_db.get_data("transactions")
        if ok:
            return data
        else:
            return []

    def get_expenses(self, category="expense", limit=None, aggregate=True):
        """
        Gets the transactions [income or expenses]
        Args:
            arggregate: Whether to return the sum of the transactions or just the transactions
        """
        category = "Expense" if category == "expense" else "Income"
        sql = "SELECT amount from transactions WHERE category = ? LIMIT = ?"

        ok, vals = self._core_db.get_data_sql(sql, (category, limit))
        if ok:
            if aggregate:
                val = sum(vals)
            else:
                return vals
        else:
            logger.warning(f"[Database] Erro getting expenses, {vals}")
            return []
        
    def get_balance(self, start_date:datetime, end_date:datetime):
        """
        Get the total balance in a given date range.
        :param start_date:
        :param end_date:
        :return:
        """
        query = """
        SELECT 
            COALESCE(SUM(CASE WHEN category = 'Income' THEN amount ELSE 0 END),0) -
            COALESCE(SUM(CASE WHEN category = 'Expense' THEN amount ELSE 0 END), 0)
            AS balance
        FROM transactions WHERE date BETWEEN ? AND ?
        """
        start_date, end_date = to_sqlite_date(start_date), to_sqlite_date(end_date)
        ok, vals = self._core_db.get_data_sql(query, (start_date, end_date), True)
        if ok:
            # Query has succeeded
            return vals[0]  # get only the balance
        else:
            logger.info(f"[Database] Get balance failed, error, {vals}")
            return None

    def get_total_expense(self, start_date:datetime, end_date: datetime):
        """
        Get total expenses within a given date
        :param start_date:
        :param end_date:
        :return:
        """
        start_date, end_date = to_sqlite_date(start_date), to_sqlite_date(end_date)
        query = """
            SELECT COALESCE(SUM(amount), 0) 
            FROM transactions
            WHERE category = 'Expense' AND date BETWEEN ? AND ?
        """
        ok, vals = self._core_db.get_data_sql(query, (start_date, end_date), True)
        if ok:
            return vals[0]  # get only the expense numerical value
        else:
            logger.warning(f"[Database] Failed to get total expenses. Error, {vals}")
            return []

    def get_total_income(self, start_date, end_date):
        """
        Get the total income for a given date range
        :param start_date:
        :param end_date:
        :return: balance(float) or None
        """
        start_date, end_date = to_sqlite_date(start_date), to_sqlite_date(end_date)
        query = """
            SELECT COALESCE(SUM(amount), 0) 
            FROM transactions
            WHERE category = 'Income' AND date BETWEEN ? AND ?
        """
        ok, values = self._core_db.get_data_sql(query, (start_date, end_date), True)
        if ok:
            return values[0]  # Get only the numeric
        else:
            logger.warning(f"[Databas] Failed to get the income. Error, {values}")
            return None

    def get_balance_up_to(self, end_date: datetime):
        """
        Get the account balance upto the given date
        :param end_date:
        :return: Balance(float) or None
        """
        end_date = to_sqlite_date(end_date)
        query = """
            SELECT 
                COALESCE(SUM(CASE WHEN category = 'Income' THEN amount ELSE 0 END), 0) -
                COALESCE(SUM(CASE WHEN category = 'Expense' THEN amount ELSE 0 END), 0) 
                AS balance
            FROM transactions
            WHERE date <= ?
            """
        ok, values = self._core_db.get_data_sql(query, (end_date, ), True)
        if ok:
            return values[0]
        else:
            logger.warning(f"[Database] Failed to get balance upto {end_date.strftime('%Y-%m-%d')}")
            return None

    def get_daily_summary(self, start_date:datetime, end_date:datetime):
        """
        Group totals by day between two dates
        Usage:
            rows = get_daily_summary(conn, "2025-08-01", "2025-08-31")
            for day, income, expense in rows:
                print(f"{day} | Income: {income:.2f} | Expense: {expense:.2f}")

        :param start_date:
        :param end_date:
        :return:
        """
        start_date, end_date = to_sqlite_date(start_date), to_sqlite_date(end_date)
        query = """
            SELECT 
                DATE(date) AS day,
                COALESCE(SUM(CASE WHEN category = 'Income' THEN amount ELSE 0 END), 0) AS total_income,
                COALESCE(SUM(CASE WHEN category = 'Expense' THEN amount ELSE 0 END), 0) AS total_expense
            FROM transactions
            WHERE date BETWEEN ? AND ?
            GROUP BY DATE(date)
            ORDER BY DATE(date);
            """
        ok, values = self._core_db.get_data_sql(query, (start_date, end_date))
        if ok:
            return values
        else:
            logger.warning(f"[Database] Daily summary failed. Error, {values}")
            return None

    def get_monthly_summary(self, start_date, end_date):
        """
        Aggregates by month (YYYY-MM) for broader views
        Usage:
        rows = get_monthly_summary(conn, "2025-01-01", "2025-12-31")
        for month, income, expense in rows:
            print(f"{month} | Income: {income:.2f} | Expense: {expense:.2f}")

        :param start_date:
        :param end_date:
        :return:
        """
        start_date, end_date = to_sqlite_date(start_date), to_sqlite_date(end_date)
        query = """
            SELECT 
                STRFTIME('%Y-%m', date) AS month,
                COALESCE(SUM(CASE WHEN category = 'Income' THEN amount ELSE 0 END), 0) AS total_income,
                COALESCE(SUM(CASE WHEN category = 'Expense' THEN amount ELSE 0 END), 0) AS total_expense
            FROM transactions
            WHERE date BETWEEN ? AND ?
            GROUP BY STRFTIME('%Y-%m', date)
            ORDER BY STRFTIME('%Y-%m', date);
        """
        ok, values = self._core_db.get_data_sql(query, (start_date, end_date))
        if ok:
            return values
        else:
            logger.warning(f"[Database] Failed to get monthly summary. Error {values}")
            return None

    def get_daily_running_balance(self, start_date, end_date):
        """
        A running (cumulative) balance shows how your financial position changes over time, e.g. `after each day/month,
        how much money is left.`

        Usage:
            rows = get_daily_running_balance(conn, "2025-08-01", "2025-08-31")
            for day, inc, exp, balance in rows:
                print(f"{day} | Income: {inc:.2f} | Expense: {exp:.2f} | Balance: {balance:.2f}")

        :param start_date:
        :param end_date:
        :return:
        """
        start_date, end_date = to_sqlite_date(start_date), to_sqlite_date(end_date)
        query = """
            WITH daily AS (
                SELECT 
                    DATE(date) AS day,
                    COALESCE(SUM(CASE WHEN category = 'Income' THEN amount ELSE 0 END), 0) AS total_income,
                    COALESCE(SUM(CASE WHEN category = 'Expense' THEN amount ELSE 0 END), 0) AS total_expense
                FROM transactions
                WHERE date BETWEEN ? AND ?
                GROUP BY DATE(date)
            )
            SELECT 
                day,
                total_income,
                total_expense,
                SUM(total_income - total_expense) OVER (ORDER BY day) AS running_balance
            FROM daily
            ORDER BY day;
        """
        ok, values = self._core_db.get_data_sql(query, (start_date, end_date))
        if ok:
            return values
        else:
            logger.warning(f"[Database] Failed getting daily running balance. Error, {values}")
            return None

    def get_monthly_running_balance(self, start_date, end_date):
        """
        Get the accumulative running balance

        Usage:
            rows = get_monthly_running_balance(conn, "2025-01-01", "2025-12-31")
            for month, inc, exp, balance in rows:
                print(f"{month} | Income: {inc:.2f} | Expense: {exp:.2f} | Balance: {balance:.2f}")

        :param start_date:
        :param end_date:
        :return:
        """
        start_date, end_date = to_sqlite_date(start_date), to_sqlite_date(end_date)
        query = """
            WITH monthly AS (
                SELECT 
                    STRFTIME('%Y-%m', date) AS month,
                    COALESCE(SUM(CASE WHEN category = 'Income' THEN amount ELSE 0 END), 0) AS total_income,
                    COALESCE(SUM(CASE WHEN category = 'Expense' THEN amount ELSE 0 END), 0) AS total_expense
                FROM transactions
                WHERE date BETWEEN ? AND ?
                GROUP BY STRFTIME('%Y-%m', date)
            )
            SELECT 
                month,
                total_income,
                total_expense,
                SUM(total_income - total_expense) OVER (ORDER BY month) AS running_balance
            FROM monthly
            ORDER BY month;
        """
        ok, values = self._core_db.get_data_sql(query, (start_date, end_date))
        if ok:
            return values
        else:
            logger.warning(f"[Database] Failed to get monthly balance. Error, {values}")
            return None

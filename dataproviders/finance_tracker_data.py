"""
For a good approach this is where I will add user access to the database
for CRUD. For now just inherit from FinanceTrackingDatabase
"""
from core.database.database import FinanceTrackingDatabase


class Database(FinanceTrackingDatabase):
    pass



from datetime import datetime
from dataproviders.finance_tracker_data import Database


class HomeModel:

    def __init__(self):
        self._data_provider = Database()

    def get_balance(self, start_date:datetime, end_date:datetime):
        """
        Get the total balance upto the given date
        :param start_date:
        :param end_date:
        :return:
        """
        return self._data_provider.get_balance(start_date, end_date)

    def get_expenses(self, start_date:datetime, end_date:datetime):
        """
        Get expenses in a given date range
        :param start_date:
        :param end_date:
        :return:
        """
        return self._data_provider.get_total_expense(start_date, end_date)

    def get_income(self, start_date:datetime, end_date:datetime):
        """
        Get income in a given date range
        :param start_date:
        :param end_date:
        :return:
        """
        return self._data_provider.get_total_income(start_date, end_date)

    def get_daily_summary(self, start_date:datetime, end_date:datetime):
        """
        Get dailiy summary of income and expenses
        :param start_date:
        :param end_date:
        :return:
        """
        return self._data_provider.get_daily_summary(start_date, end_date)

    def get_balance_upto(self, end_date: datetime):
        """
        Get wallet balance up to a certain period of time
        :param end_date:
        :return:
        """
        return self._data_provider.get_balance_up_to(end_date)

    def get_monthly_summary(self, start_date:datetime, end_date:datetime):
        """
        Get monthly summary in a given date range
        :param start_date:
        :param end_date:
        :return:
        """
        return self._data_provider.get_monthly_summary(start_date, end_date)

    def get_daily_running_balanc(self, start_date:datetime, end_date:datetime):
        """
        Get daily income and expenses for a given date range
        :param start_date:
        :param end_date:
        :return:
        """
        return self._data_provider.get_daily_running_balance(start_date, end_date)

    def get_monthly_running_balance(self, start_date:datetime, end_date:datetime):
        """
        Get monthly balance for a given date range
        :param start_date:
        :param end_date:
        :return:
        """
        return self._data_provider.get_monthly_running_balance(start_date, end_date)

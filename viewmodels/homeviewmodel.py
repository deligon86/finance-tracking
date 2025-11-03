from kivy.event import EventDispatcher
from kivy.properties import (
    ListProperty, StringProperty, NumericProperty
)
from models.homemodel import HomeModel
from datetime import datetime


class HomeViewModel(EventDispatcher):
    # 4 categories for the balances and incomes, expenses to prevent confusion.
    # Will have to implement a better way in which each category has a view model for better handling
    # and clean code

    # My balance
    my_balance_total_balance = NumericProperty(0)
    my_balance_total_income = NumericProperty(0)
    my_balance_total_expense = NumericProperty(0)

    # Expense category
    expense_total_expense = NumericProperty(0)
    expense_distribution = ListProperty([])

    # My income
    my_income_total_income = NumericProperty(0)

    # Statics
    statistics_total_income = NumericProperty(0)
    statistics_total_expense = NumericProperty(0)
    statistics_distribution = ListProperty([])

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.model = HomeModel()
        self.categories = ["my_balance", "expense", "my_income", "statistics"]

    def fetch_income(self, start_date:datetime, end_date:datetime, category="my_balance"):
        """
        Get the total income
        :param start_date:
        :param end_date:
        :return:
        """
        if category.lower() in self.categories:
            income = self.model.get_income(start_date, end_date)
            match category.lower():
                case "my_income":
                    self.my_income_total_income = income
                case "statistics":
                    self.statistics_total_income = income
        else:
            logger.warning(f"[Dashboard] Could not fetch income, category `{category}` not recognized")

    def fetch_expense(self, start_date:datetime, end_date:datetime, category="expense"):
        """
        Get the total expenses
        :param start_date:
        :param end_date:
        :return:
        """
        if category.lower() in self.categories:
            expense = self.model.get_expenses(start_date, end_date)
            match category.lower():
                case "expense":
                    self.expense_total_expense = expense
                case "my_income":
                    self.my_balance_total_expense = expense
                case "statistics":
                    self.statistics_total_expense = expense
        else:
            logger.warning(f"[Dashboard] Could not fetch daily distribution for category `{category}`. "
                       f"Category not recognized")

    def fetch_balance(self, start_date:datetime, end_date:datetime):
        """
        Get the total available wallet balance
        :param start_date:
        :param end_date:
        :return:
        """
        self.my_balance_total_balance = self.model.get_balance(start_date, end_date)

    def fetch_balance_upto(self, end_date:datetime):
        """
        Get total balance initially up to the specified date
        :param end_date:
        :return:
        """
        self.my_balance_total_balance = self.model.get_balance_upto(end_date)

    def fetch_daily_summary(self, start_date:datetime, end_date:datetime, category="expense"):
        """
        Get running
        :param start_date:
        :param end_date:
        :param category
        :return:
        """
        if category.lower() in self.categories:
            distribution = self.model.get_daily_summary(start_date, end_date)
            match category.lower():
                case "expense":
                    self.expense_distribution = distribution
                case "statistics":
                    self.statistics_distribution = distribution
        else:
            logger.warning(f"[Dashboard] Could not fetch daily distribution for category `{category}`. "
                           f"Category not recognized")

    def fetch_monthly_summary(self, start_date, end_date):
        """
        :param start_date:
        :param end_date:
        :return:
        """
        return self.model.get_monthly_summary(start_date, endd_date)

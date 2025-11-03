import random
from kivy.properties import ListProperty, NumericProperty, OptionProperty
from kivymd.uix.screen import MDScreen
from views.homeview.dashboard_widgets import (
    DashboardItemLabelLink, MoneyLabel, DashboardChartWidget
)
from views.charts.wave_chart import WaveChart
from viewmodels.homeviewmodel import HomeViewModel
from kivymd.uix.button.button import MDButtonText
from kivymd.uix.pickers.datepicker.datepicker import MDModalDatePicker


class HomeView(MDScreen):
    date_category = OptionProperty("", options=["", "my_balance", "expense", "my_income", "statistics"],
                                   force_dispatch=True)
    def __init__(self, *args, **kwargs):
        super(HomeView, self).__init__(*args, **kwargs)
        self.view_model = HomeViewModel()
        self.view_model.bind(
            my_balance_total_balance=self.on_my_balance,
            my_balance_total_income=self.on_my_balance_income,
            my_balance_total_expense=self.on_my_balance_expense,
            expense_total_expense=self.on_expenses,
            expense_distribution=self.on_income_expense_distribution,
            my_income_total_income=self.on_income,
            statistics_total_income=self.on_statistics_income,
            statistics_total_expense=self.on_statistics_expense,
            statistics_distribution=self.on_statistics_distribution
        )
        self.bind(date_category=self.on_category)
        self.date_picker = MDModalDatePicker(on_ok=self.on_date_picker_ok)
        values = []
        for _ in range(2):
            v = [random.randrange(0, random.randrange(20000, 100000)) for n in range(30)]
            values.append(v)
            
        wcolor = self.theme_cls.surfaceContainerHighColor
        wcolor[-1] = .8
        self.chart = DashboardChartWidget(values=values, y_axis_label="Amount",
                                          x_axis_label="Days", wave_color=wcolor,
                                          line_chart_color=self.theme_cls.tertiaryColor,
                                          chart_color=self.theme_cls.surfaceContainerHighColor)
        self.ids.chart_parent.add_widget(self.chart)
        self.set_up_expense_mini_chart()

    def set_up_expense_mini_chart(self):
        self.expense_chart = WaveChart(y_values=[[random.randrange(0, random.randrange(20000, 100000)) for n in range(30)]],
                                       color=self.theme_cls.tertiaryColor, line_size=1, use_wave_block=True
                                       )
        self.ids.expense_chart_parent.add_widget(self.expense_chart)

    def set_button_text(self, button, text):
        """
        Update button text
        :param button:
        :param text:
        :return:
        """
        label = [widget for widget in button.children if isinstance(widget, MDButtonText)]
        if label:
            label[0].text = text

    def on_date_button_press(self, category):
        self.date_category = category
        print("Selected category: ", category)

    def on_category(self, _, category):
        """
        When category is set, we have to open the date picker
        :param _:
        :param category:
        :return:
        """
        if category == "income":
            self.date_picker.mode = "picker"
        else:
            self.date_picker.mode = "range"

        self.date_picker.open()

    def on_date_picker_ok(self, date_picker: MDModalDatePicker):
        """
        :param date_picker:
        :return:
        """
        date = date_picker.get_date()
        date_picker.dismiss()
        if self.date_category == "my_income":
            # get only the first date
            end_date = date[0]
        else:
            start_date, end_date = date[0], date[-1]

        # Get data
        match self.date_category:
            case "my_balance":
                self.view_model.fetch_balance(start_date, end_date)
                self.view_model.fetch_income(start_date, end_date, self.date_category)
                self.view_model.fetch_expense(start_date, end_date, self.date_category)
                self.set_button_text(self.ids.balance_button, end_date.strftime("%b %Y"))
            case "my_income":
                self.view_model.fetch_income(start_date, end_date, "my_income")
                self.set_button_text(self.ids.income_button, end_date.strftime("%b %Y"))
            case "expense":
                self.view_model.fetch_expense(start_date, end_date, "expense")
                self.view_model.fetch_daily_summary(start_date, end_date, "expense")
                self.set_button_text(self.ids.expense_button, end_date.strftime("%b %Y"))
            case "statistics":
                self.view_model.fetch_income(start_date, end_date, "statistics")
                self.view_model.fetch_expense(start_date, end_date, "statistics")
                self.view_model.fetch_daily_summary(start_date, end_date, "statistics")
                self.set_button_text(self.ids.statistics_button, end_date.strftime("%b %Y"))

    # my balance card
    def on_my_balance(self, _, balance):
        """
        Set the balance
        :param _:
        :param balance:
        :return:
        """
        self.ids.total_balance.amount = balance

    def on_my_balance_income(self, _, income):
        """
        Set the total earned income on my balance card
        :param _:
        :param income:
        :return:
        """
        self.ids.total_earned.amount = income

    def on_my_balance_expense(self, _, expense):
        """
        Sets the total accrued expense in my balance card
        :param _:
        :param expense:
        :return:
        """
        self.ids.total_income.amount = expense

    # expense card
    def on_expenses(self, _, expense):
        """
        Set expense
        :param _:
        :param expense:
        :return:
        """
        self.ids.total_expense.amount = expense

    def on_income_expense_distribution(self, _, distribution):
        """
        Set daily income-expense distribution on the graph
        :param _:
        :param distribution:
        :return:
        """
        # should set chart here

    # income card
    def on_income(self, _, income):
        """
        Set income
        :param _:
        :param income:
        :return:
        """
        self.ids.monthly_income.amount = income

    # statistics
    def on_statistics_income(self, _, income):
        """
        :param _:
        :param income:
        :return:
        """
        self.ids.stats_income.amount = income

    def on_statistics_expense(self, _, expense):
        """
        :param _:
        :param expense:
        :return:
        """
        self.ids.stats_expense.amount = expense

    def on_statistics_distribution(self, _, distribution):
        """
        :param _:
        :param distribution:
        :return:
        """
        if distribution:
            days, incomes, expenses = zip(*distribution)
            income_expense = list(zip(incomes, expenses))
            if self.chart:
                self.chart.values = income_expense


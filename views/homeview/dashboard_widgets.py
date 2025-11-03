import locale
import numpy as np
from kivy.clock import Clock
from kivy.metrics import dp
from kivymd.uix.boxlayout import MDBoxLayout
from kivy.properties import NumericProperty, StringProperty, ListProperty, ColorProperty, OptionProperty
from kivymd.uix.card import MDCard
from kivymd.uix.floatlayout import MDFloatLayout

from views.charts import AxisLabel
from views.charts.wave_chart import WaveChart


locale.setlocale(locale.LC_ALL, '')


def format_amount(amount:float|int, shorten=False):
    """
    :param amount:
    :return:
    """
    if not shorten:
        amount = round(amount, 2)
        amount = locale.format_string("%f", amount, grouping=True)
        whole, cent = amount.split('.')

        return f"{whole}.{cent[0:2]}"
    else:
        if amount >= 1000000000:
            # billions
            return f"{amount / 1000000000:.1f}B"
        elif amount >= 1000000:
            return f"{amount / 1000000:.1f}M"
        elif amount >= 1000:
            return f"{amount / 1000:.1f}K"
        else:
            return str(amount)


class DashboardCard(MDCard):

    def on_enter(self, *args):
        """
        :param args:
        :return:
        """
        #self.md_bg_color = self.theme_cls.surfaceDimColor

    def on_leave(self, *args):
        self.md_bg_color = self.theme_cls.secondaryContainerColor


class MoneyLabel(MDBoxLayout):
    currency = StringProperty(defaultvalue="$")
    amount = NumericProperty(defaultvalue=0.00)
    font_role = StringProperty(defaultvalue="medium")

    def __init__(self, *args, **kwargs):
        super(MoneyLabel, self).__init__(*args, **kwargs)
        self.bind(amount=self.on_amount)

    def on_amount(self, _, value):
        """
        If an amount changes
        :param _: instance
        :param value: amount
        :return:
        """
        amount = format_amount(value)
        whole, cent = amount.split(".")
        self.set_amount(whole, cent)

    def set_amount(self, figure, cents):
        """
        :param figure:
        :param cents:
        :return:
        """
        self.ids.whole.text = self.currency + figure
        self.ids.cents.text = "." + cents
        #self.ids.whole.width = dp(len(self.ids.whole.text)*24)
        #self.ids.cents.width = dp(len(self.ids.cents.text)*15)


class DashboardItemLabelLink(MDBoxLayout):
    text = StringProperty()
    icon = StringProperty()
    amount = NumericProperty()
    currency = StringProperty(defaultvalue="$")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.bind(amount=self.on_amount)

    def on_amount(self, _, value):
        """
        :param _:
        :param value:
        :return:
        """
        amount = format_amount(value)
        self.ids.amount.text = self.currency + amount


class DashboardItemIncomeAmountItem(MDBoxLayout):
    category = StringProperty()
    amount = NumericProperty()
    currency = StringProperty(defaultvalue="$")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.bind(amount=self.on_amount)

    def on_amount(self, _, value):
        """
        :param _:
        :param value:
        :return:
        """
        self.ids.amount.text = self.currency + format_amount(value, shorten=True)


class Separator(MDBoxLayout):
    separator_size = NumericProperty('3dp')
    separator_orientation = StringProperty(defaultvalue='horizontal')
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        #self.bind(separator_orientation=self.on_separator_orientation)
        self.on_separator_orientation(self, self.separator_orientation)

    def on_separator_orientation(self, _, orientation):
        """
        :param _:
        :param orientation:
        :return:
        """
        if orientation == "horizontal":
            self.size_hint_x = None
            self.size_hint_y = 1
            self.width = self.separator_size
        else:
            self.size_hint_x = 1
            self.size_hint_y = None
            self.height = self.separator_size

        self.radius = [self.separator_size // 2] * 4 if self.separator_size % 2 != 0 else [1] * 4
        self.theme_bg_color = "Custom"
        self.md_bg_color = self.theme_cls.primaryColor


class DashboardStatisticsInfoItem(MDBoxLayout):
    category = OptionProperty("income", options=["income", "expense"])
    amount = NumericProperty(defaultvalue=0.00)
    currency = StringProperty(defaultvalue="$")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.bind(amount=self.on_amount)

    def on_amount(self, _, value):
        """
        :param _:
        :param value:
        :return:
        """
        value = format_amount(value)
        self.ids.amount_lbl.text = f"{self.currency}{value}"


# Plotting widgets
class DashboardChartWidget(MDBoxLayout):
    values = ListProperty([])
    days = NumericProperty(30)
    y_axis_label = StringProperty()
    x_axis_label = StringProperty()
    wave_color = ColorProperty()
    line_chart_color = ColorProperty()
    chart_color = ColorProperty()
    line_size = NumericProperty(2)
    """_summary_
    `values` comma separated values [[y_values 1], [y_values_2], ...]
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.wave_chart = WaveChart(
            y_values=self.values, color=self.line_chart_color,
            lower_color=self.wave_color,
            md_bg_color=self.chart_color,
            line_size=self.line_size
        )
        self.bind(values=self.on_values,
                  wave_color=self.on_wave_color,
                  line_chart_color=self.on_line_chart_color
                  )

        self.ids.wave_parent.add_widget(self.wave_chart)
        Clock.schedule_once(self.plot_value_labels, .8)

    def on_wave_color(self, *args):
        if hasattr(self, 'wave_chart'):
            self.wave_chart.lower_color = self.wave_color

    def on_line_chart_color(self, *args):
        if hasattr(self, 'wave_chart'):
            self.wave_chart.color = self.line_chart_color

    def on_values(self, *args):
        if self.values:
            if hasattr(self, 'wave_chart'):
                self.wave_chart.y_values = self.values
                self.plot_value_labels()

    def plot_value_labels(self, *args):
        """
        :return:
        """
        self.ids.y_axis_indicator_parent.clear_widgets()
        max_value = int(np.max(self.values))
        spaced = np.linspace(0, max_value, num=5)
        spaced = list(map(float, spaced))
        if max_value == 0:
            max_value = 1

        # add y value
        lbl = AxisLabel(text=str(format_amount(0, shorten=True)), pos_hint={"x": .4, "center_y": 0.4}, halign="left")
        self.ids.y_axis_indicator_parent.add_widget(lbl)
        for idx, value in enumerate(spaced):
            if idx == len(spaced) - 1:
                norm_val = value / max_value
                y = self.ids.wave_parent.y + (1 - norm_val) * self.ids.wave_parent.height
                y = min(max(self.ids.wave_parent.y, y), self.ids.wave_parent.y + self.ids.wave_parent.height)
                y /= 100
                y = .95 - y
                hint = {"x": .4, "y": y}
                lbl = AxisLabel(text=str(format_amount(value, shorten=True)), pos_hint=hint, halign="left")
                self.ids.y_axis_indicator_parent.add_widget(lbl)
                print("Y Label size hint: ", hint)

        # add x labels
        x_spaced = list(map(int, np.linspace(1, self.days, num=10)))
        lbl_width = self.ids.x_parent.width / len(x_spaced)
        for idx, value in enumerate(x_spaced):
            x = self.x + idx * lbl_width + (lbl_width * 1/4)
            label = AxisLabel(text=str(value), pos_hint={'x': x, 'center_y': .5})
            self.ids.x_parent.add_widget(label)
            


from kivymd.uix.boxlayout import MDBoxLayout
from kivy.properties import (
    StringProperty
)
import datetime


class TransactionAddItem(MDBoxLayout):
    name = StringProperty()
    value = StringProperty()
    hint_text = StringProperty()

    def get_value(self):
        if self.name.lower() != "date":
            return self.value if self.value else self.ids.field.text
        else:
            value = self.value if self.value else self.ids.field.text
            return datetime.datetime.strptime(value, "%Y/%m/%d %H:%M")

    def set_value(self, value):
        self.value = value

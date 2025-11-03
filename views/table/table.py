import asynckivy
from kivy.metrics import dp
from kivy.properties import (
    StringProperty, OptionProperty, ListProperty,
    BooleanProperty, NumericProperty, ObjectProperty, ColorProperty
)
from kivymd.uix.behaviors import BackgroundColorBehavior
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.card.card import MDCard
from kivymd.uix.gridlayout import MDGridLayout
from kivymd.uix.label.label import MDIcon, MDLabel
from kivymd.uix.menu import MDDropdownMenu
from kivymd.uix.behaviors.hover_behavior import HoverBehavior
from kivymd.uix.behaviors.ripple_behavior import RectangularRippleBehavior
from kivymd.uix.behaviors.focus_behavior import FocusBehavior
from kivy.uix.recycleboxlayout import RecycleBoxLayout
from kivy.factory import Factory
from exceptions.exceptions import TableRowMismatchError
from viewmodels.table.table import TableViewModel

"""
What am trying to achieve:
    Create a custom Table 
   .-------------------------------.
   |  Columns [TableHeader]        |
   | ----------------------------- |
   |                               |
   |  Table Data [RecycleView]     |
   |                               |
   | ----------------------------- |
   |  Footer [TableFooter]         |
   [_______________________________]
"""


class MyDirtyRecycleView(MDBoxLayout):
    data = ListProperty([], force_dispatch=True)
    view_class = StringProperty()
    layout = ObjectProperty()
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

    def on_data(self, _, data):
        """
        :param _:
        :param data:
        :return:
        """
        if data:
            self.layout.clear_widgets()
            for row in data:
                view_class  = row.pop('viewclass')
                if view_class in Factory.classes:
                    cls = Factory.classes[view_class]['cls']()
                    for name, value in row.items():
                        setattr(cls, name, value)
                    self.layout.add_widget(cls)


class MDRecycleBoxLayout(RecycleBoxLayout, BackgroundColorBehavior):
    pass


class TableHeader(MDCard):
    text = StringProperty()
    index = NumericProperty()
    text_align = OptionProperty("left", options=["left", "center", "right"])
    when_clicked = ObjectProperty(None)
    sort_order = OptionProperty("default", options=["default", "asc", "desc"], force_dispatch=True)
    radius = [10] * 4
    theme_bg_color = "Custom"
    def __init__(self, **kwargs):
        super(TableHeader, self).__init__(**kwargs)
        self.bind(sort_order=self._on_sort_order)
        self.icon = MDIcon(pos_hint={"center_x": .5, "center_y": .5})

    def _on_sort_order(self, instance, value):
        """
        :param instance:
        :param value:
        :return:
        """
        if value == "default":
            self.ids.icon_cont.clear_widgets()
        elif value == "asc":
            self.icon.icon = "chevron-up"
            if self.icon not in self.ids.icon_cont.children:
                self.ids.icon_cont.add_widget(self.icon)
        else:
            self.icon.icon = "chevron-down"
            if self.icon not in self.ids.icon_cont.children:
                self.ids.icon_cont.add_widget(self.icon)

    def on_press(self, *args) -> None:
        if self.sort_order == "default":
            self.sort_order = "asc"
        elif self.sort_order == "asc":
            self.sort_order = "desc"
        else:
            self.sort_order = "default"

    def on_release(self, *args) -> None:
        if self.when_clicked:
            self.when_clicked(self)


class TableDataLabel(MDLabel):
    shorten = True
    shorten_from = "right"


class TableRow(MDGridLayout, HoverBehavior, RectangularRippleBehavior):
    row_data = ListProperty(force_dispatch=True)
    ripple_behavior = BooleanProperty(False)
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.bind(ripple_behavior=self._on_ripple_behavior)
        self.cols = 10
        self.rows = 1
        self.updated = False
        self.bind(row_data=self.on_row_data)

    def _on_ripple_behavior(self, _, ripple):
        self.ripple_effect = not self.ripple_effect

    def on_row_data(self, _, data):
        """
        :return:
        """
        if data:
            if not self.updated:

                cols = len(self.row_data)
                if self.cols < cols:
                    self.cols = cols
                #print(f"COls: {self.cols} Data: {len(self.row_data)} D: {self.row_data}")
                for item in self.row_data:
                    self.add_widget(TableDataLabel(text=str(item), padding=[10]*4, pos_hint={"center_x": .5, "center_y": .5}))
                self.updated = True

    def on_enter(self):
        self.md_bg_color = self.focus_color

    def on_leave(self):
        self.md_bg_color = self.parent.md_bg_color


class TableFooter(MDBoxLayout):
    current_page = NumericProperty(1)
    navigate = OptionProperty("", options=["", "next", "prev"], force_dispatch=True)
    max_rows = NumericProperty()
    rows_per_page = NumericProperty(force_dispatch=True)

    def __init__(self, **kwargs):
        super(TableFooter, self).__init__(**kwargs)
        self.bind(rows_per_page=self.on_rows_per_page)
        menu_items = [
            {
                "text": str(n),
                "on_release": lambda x=str(n): self.set_max_page(x)
            } for n in range(self.max_rows)
        ]
        self.drop_down = MDDropdownMenu(items=menu_items)

    def set_page(self, page_num):
        """
        :param page_num:
        :return:
        """
        self.ids.page.text = f"Page {page_num}"

    def set_max_page(self, page_text):
        """
        :param page_text:
        :return:
        """
        rows = int(page_text)
        if rows > 0:
            self.rows_per_page = rows

    def set_rows_per_page(self, text):
        """
        :param text:
        :return:
        """
        self.drop_down.dismiss()
        self.rows_per_page = int(text)

    def navigate_page(self, direction):
        """
        :param direction:
        :return:
        """
        self.navigate = direction

    def open_rows_limit_drop(self):
        if not self.drop_down.caller:
            self.drop_down.caller = self.ids.drop_text
        self.drop_down.open()

    def on_rows_per_page(self, _, rows):
        """
        :param _:
        :param rows:
        :return:
        """
        if rows > 0 and "drop_text" in self.ids:
            self.ids.drop_text.text = f"Rows {rows}"


class TableView(MDBoxLayout):
    columns = ListProperty([], force_dispatch=True)
    use_pagination = BooleanProperty(False, force_dispatch=True)
    rows_per_page = NumericProperty(10, force_dispatch=True)
    data = ListProperty([], force_dispatch=True)
    header_height = NumericProperty(52)  # table headers height
    footer_height = NumericProperty(48)
    row_height = NumericProperty(56)
    row_focus_color = ColorProperty()
    max_row_per_page = NumericProperty(100)
    radius = [10] * 4
    theme_bg_color = "Custom"

    def __init__(self, **kwargs):
        super(TableView, self).__init__(**kwargs)
        self.view_model = TableViewModel(limit=self.rows_per_page)
        self.view_model.bind(data_updated=self.on_data_updated)
        self.bind(
            columns=self.on_columns,
            data=self.on_table_data,
            rows_per_page=self.on_rows_per_page,
            use_pagination=self.on_use_pagination,
        )
        self.footer = TableFooter(max_rows=self.max_row_per_page)
        self.footer.bind(navigate=self.on_navigate_pages,
                         rows_per_page=self.on_rows_per_page)
        self.md_bg_color = self.theme_cls.surfaceContainerHighColor

    def add_row(self, row):
        """
        :param row:
        :return:
        """
        if len(row) == len(self.columns):
            self.view_model.add_row(row)
        else:
            raise TableRowMismatchError("Invalid row data length", len(self.columns))

    def add_rows(self, rows):
        """
        :param rows:
        :return:
        """
        # check row integrity
        check = [row for row in rows if len(row) != len(self.columns)]
        if any(check):
            raise TableRowMismatchError(f"Invalid row data length in items: {check}", len(self.columns))
        else:
            self.view_model.update_table_data(rows)

    def clear(self):
        """
        Clear table
        :return:
        """
        self.view_model.clear_data()

    def get_row_count(self):
        return self.view_model.get_row_count()

    def on_columns(self, instance, columns):
        """
        :param instance:
        :param columns:
        :return:
        """
        if columns:
            self.ids.header_container.md_bg_color = self.theme_cls.surfaceContainerHighestColor
            self.ids.header_container.clear_widgets()
            for idx, column in enumerate(columns):
                self.ids.header_container.add_widget(
                    TableHeader(
                        text=column,
                        index=idx,
                        when_clicked=self.on_header_click,
                        md_bg_color=self.ids.header_container.md_bg_color
                    )
                )

    def on_data_updated(self, instance, updated):
        """
        If view model data is updated
        :param instance:
        :param updated:
        :return:
        """
        #print("Data updated: ", updated)
        if updated:
            # make changes. To get the current data without changing the pagination: go back and forward
            self.view_model.get_table_data_limited("forward")
            data = self.view_model.get_table_data_limited("backward")
            #print("data: ", back)
            self.populate_table(data)

    def on_header_click(self, header: TableHeader):
        """
        :param header:
        :return:
        """
        self.view_model.sort_table_data(header.index, header.sort_order)

    def on_navigate_pages(self, instance, direction):
        """
        :param instance:
        :param direction:
        :return:
        """
        data = self.view_model.get_table_data_limited("forward" if direction == "next" else "backward")
        if data:
            self.footer.set_page(self.view_model.current_page)
            self.populate_table(data)

    def on_rows_per_page(self, instance, rows_per_page):
        """
        :param instance:
        :param rows_per_page:
        :return:
        """
        if rows_per_page > 0 and hasattr(self, 'view_model'):
            # set limit which will trigger update
            self.view_model.limit = rows_per_page

    def on_table_data(self, instance, data):
        """
        :param instance:
        :param data:
        :return:
        """
        if data:
            self.view_model.update_table_data(data)

    def on_use_pagination(self, instance, use):
        """
        :param instance:
        :param use:
        :return:
        """
        if use:
            self.ids.pagination.height = dp(self.footer_height)
            self.ids.pagination.add_widget(self.footer)
        else:
            self.ids.pagination.clear_widgets()
            self.ids.pagination.height = dp(0)
            
    def populate_table(self, data):
        """
        :param data:
        :return:
        """
        table_data = []
        height = self.ids.recycler_cont.height /self.rows_per_page
        #print("height: ", height)
        for row in data:
            row_widget = {
                "viewclass": "TableRow",
                "row_data": row,
                "focus_color": self.row_focus_color
                          }
            table_data.append(row_widget)

        self.ids.recycler.data = table_data
        #self.ids.recycler.refresh_from_data()
        #print("RCD: ", self.ids.recycler.data)

    def search_transaction(self, text):
        """
        :param text:
        :return:
        """
        if text:
            asynckivy.start(self.view_model.search_transaction(text))

    def reset(self):
        """
        :return:
        """
        self.view_model.reset_data()

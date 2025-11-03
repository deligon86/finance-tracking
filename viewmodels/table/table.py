import re

from kivy.event import EventDispatcher
from kivy.properties import ListProperty, BooleanProperty, NumericProperty

from models.table.table import TableModel


class TableViewModel(EventDispatcher):
    limit = NumericProperty(5, force_dispatch=True)
    data_updated = BooleanProperty(defaultvalue=False, force_dispatch=True)
    data = ListProperty([])
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._model = TableModel()
        self.data = self._model.get_data()
        self.bind(limit=self.on_limit, data_updated=self.on_data_updated)

        self.sort_column = None
        self.sort_order = "default"
        self.current_index = self.limit
        self.current_page = 1
        self._max_pages = None

    def add_row(self, row):
        curr_data = self._model.get_data()
        curr_data.append(row)
        self.update_table_data(curr_data)
        self.data_updated = True

    def calculate_max_pages(self):
        max_pages = int(len(self.data) / self.limit)
        self._max_pages = max_pages if max_pages > 0 else 1

    def clear_data(self):
        self.data.clear()
        self._model.data.clear()
        self.data_updated = True

    def get_table_data(self):
        return self.data

    def get_row_count(self):
        return len(self._model.data)

    def get_table_data_limited(self, direction="forward"):
        if direction == "forward":
            if self.current_page >= self._max_pages:
                #print(f"Currrent page: {self.current_page} Max: {self._max_pages}")
                return []
            max_ = self.current_index + self.limit
            if max_ >= len(self.data):
                max_ = len(self.data) % max_ + self.current_index

            #print(f"Forward range: {self.current_index}-{max_} Page: {max_/self.limit}")
            data = self.data[self.current_index: max_]
            self.current_index = max_
            current_page = self.current_index / self.limit
            self.current_page = int(current_page) if current_page > 0 else 1
            return data
        else:
            if self.current_page == 1:
                return self.data[:self.limit]
            min_ = self.current_index - self.limit
            if min_ < 0:
                min_ = 0
            data = self.data[min_:self.current_index]
            self.current_index = min_
            current_page = self.current_index / self.limit
            self.current_page = int(current_page) if current_page > 0 else 1
            return data

    def on_data_updated(self, _, updated):
        """
        :param _:
        :param updated:
        :return:
        """
        if updated:
            self.calculate_max_pages()

    def on_limit(self, instance, limit):
        """
        :param instance:
        :param limit:
        :return:
        """
        if limit is not None and limit > 0:
            self.data_updated = True

    def reset_data(self):
        self.data = self._model.get_data()
        self.data_updated = True

    async def search_transaction(self, transaction_text):
        """
        A coroutine to search for transactions
        :param transaction_text:
        :return:
        """
        async def search():
            data = []
            for row in self.data:
                if any([re.search(transaction_text, str(column), re.I) for column in row]):
                    data.append(row)
            return data

        self.data = await search()
        self.data_updated = True

    def sort_table_data(self, column=None, sort_order="default"):
        """
        :param column: Column index
        :param sort_order: sort order asc, desc, default
        :return:
        """
        self.sort_column = column
        self.sort_order = sort_order
        data = None
        try:
            match sort_order.lower():
                case "default":
                    data = self._model.get_data()
                case "asc":
                    data = sorted(self.data, key=lambda row: row[column])
                case "desc":
                    data = sorted(self.data, key=lambda row: row[column], reverse=True)
        except:
            pass
        
        if data:
            self.data = data
            self.data_updated = True

    def update_table_data(self, new_data):
        self._model.update_data(new_data)
        self.data = new_data
        self.calculate_max_pages()
        self.data_updated = True

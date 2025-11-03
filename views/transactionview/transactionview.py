from kivy.clock import Clock
from kivymd.uix.screen import MDScreen
from views.table.table import TableView


class TransactionHistoryView(MDScreen):

    def __init__(self, *args, **kwargs):
        transaction_vm = kwargs.pop("transaction_view_model")
        super(TransactionHistoryView, self).__init__(*args, **kwargs)

        self.transactions_view_model = transaction_vm
        self.transactions_view_model.bind(transactions_updated=self.on_data_update)
        self.table = TableView(rows_per_page=10,
                               row_focus_color=self.theme_cls.surfaceContainerHighColor)
        self.ids.table_parent.add_widget(self.table)
        #Clock.schedule_once(self.set_table_column, .8)
        self.set_table_column()

    def on_data_update(self, _, updated):
        """
        :param _:
        :param updated:
        :return:
        """
        if updated:
            data = self.transactions_view_model.transaction_data
            # update only the new data
            table_row_count = self.table.get_row_count()
            if len(data) != table_row_count:
                start_index = table_row_count - 1 if table_row_count > 0 else 0
                end_index = len(data)
                rows = data[start_index:end_index]
                self.table.add_rows(rows)

    def search_transaction(self, text):
        """
        :param text:
        :return:
        """
        self.table.search_transaction(text)

    def set_table_column(self, _=None):
        self.table.columns = ["Transaction ID", "Wallet ID", "Recipient",
                              "Amount", "Category", "Date", "Description"]
        """data = []
        wallet_id = ''.join(random.choices(string.ascii_letters, k=10))
        for n in range(60):
            tid = ''.join(random.choices(string.ascii_letters, k=10))
            res = random.choice(["Kilimall", "Jumia", "Safaricom"])
            amount = random.randint(100, 10000)
            cat = random.choice(['Salary', "Business", "Investment", "Wages"])
            d = [tid, res, wallet_id, amount, datetime.datetime.now().strftime("%d-%m-%y %H:%M:%S"),
                    cat, "Transaction description"]
            data.append(d)
            n += 1

        self.table.add_rows(data)
        """
        self.table.use_pagination = True

    def refresh(self):
        """
        Reset table data
        Check if there is new data from database or use local data
        :return:
        """
        self.ids.search.text = ""
        self.table.reset()

from kivy.event import EventDispatcher
from kivy.properties import ListProperty, BooleanProperty
from dataproviders.finance_tracker_data import Database


class TransactionViewModel(EventDispatcher):
    transaction_data = ListProperty([])
    transactions_updated = BooleanProperty(False, force_dispatch=True)
    def __init__(self, *args, **kwargs):
        super(TransactionViewModel, self).__init__(*args, **kwargs)
        # init data from service providers
        self._data_db = Database()        

    def add_transaction(self, transaction:dict):
        """
        Format and add data to database
        :param transaction:
        :return:
        """
        self._data_db.add_transaction(transaction_id=transaction['transaction id'], wallet_id=transaction['wallet id'],
                                      recipient=transaction['recipient'], amount=transaction['amount'],
                                      date=transaction['date'], category=transaction['category'],
                                      description=transaction['description']
                                      )
        self.transaction_data = self.format_data(self._data_db.get_transactions())
        self.transactions_updated = True

    @staticmethod
    def format_data(data):
        """
        :param data:
        :return:
        """
        formated = []
        for row in data:
            n_row = row[1:8]  # remove id and creation data
            formated.append(n_row)
        return formated

    def refresh_data(self):
        """
        :return:
        """
        # Pull data from data service providers
        data = self._data_db.get_transactions()
        if data:
            self.transaction_data = self.format_data(data)
            self.transactions_updated = True

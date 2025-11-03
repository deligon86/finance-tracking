from kivymd.uix.screen import MDScreen
from views.addview.addview_support_widgets import TransactionAddItem
from viewmodels.transaction_vm.transaction_vm import TransactionViewModel


class AddTransactionView(MDScreen):

    def __init__(self, **kwargs):
        transaction_view_model = kwargs.pop('transaction_view_model')
        super(AddTransactionView, self).__init__(**kwargs)
        self.transaction_view_model = transaction_view_model

    def add_transaction(self):
        """
        Record transaction
        :return:
        """
        transaction = {}
        if self._is_valid_entry():
            for child_c, child_e in zip(self.ids.trans_core.children, self.ids.trans_extra.children):
                transaction[child_c.name.lower()] = child_c.get_value()
                transaction[child_e.name.lower()] = child_e.get_value()

            transaction['description'] = self.ids.description.text
            self.transaction_view_model.add_transaction(transaction)

            # clear entries
            for child_c, child_e in zip(self.ids.trans_core.children, self.ids.trans_extra.children):
                child_c.clear_value()
                child_e.clear_value()
            self.ids.description.text = ""

    def _is_valid_entry(self):
        """
        Check if all required entries are provided
        :return:
        """
        cont1_invalid = any([child.get_value() == "" for child in self.ids.trans_core.children])
        cont2_invalid = any([child.get_value() == "" for child in self.ids.trans_extra.children])
        if cont1_invalid or cont2_invalid:
            return False
        else:
            return True


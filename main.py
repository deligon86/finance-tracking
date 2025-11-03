from kivy.core.window import Window


Window.size = [1280, 700]
Window.minimum_width = 700
Window.minimum_height = 500


from kivymd.app import MDApp
from views.homeview.homeview import HomeView
from views.addview.addview import AddTransactionView
from views.profileview.profileview import ProfileView
from views.transactionview.transactionview import TransactionHistoryView
from viewmodels.transaction_vm.transaction_vm import TransactionViewModel
from ui_file_loader import load_all_kivy_files


class FinanceTracker(MDApp):

    @property
    def screen_manager(self):
        return self.root.ids.manager

    def change_screen(self, screen):
        """
        :param screen:
        :return:
        """
        print("Screen: ", screen)
        try:
            self.screen_manager.current = screen
        except Exception as e:
            print(e)
    
    def on_start(self):
        """
        Init data
        """
        self.transaction_view_model.refresh_data()

    def build(self):
        """
        :return:
        """
        load_all_kivy_files("kivy_files")
        self.theme_cls.theme_style = "Dark"
        self.theme_cls.primary_palette = "Purple"
        self.theme_cls.primary_hue = 400

        self.transaction_view_model = TransactionViewModel()
        self.root.ids.manager.add_widget(TransactionHistoryView(name="history",
                                                                transaction_view_model=self.transaction_view_model))
        self.root.ids.manager.add_widget(HomeView(name="home"))
        self.root.ids.manager.add_widget(ProfileView(name="profile"))
        self.root.ids.manager.add_widget(AddTransactionView(name="add",
                                                            transaction_view_model=self.transaction_view_model))


if __name__ == "__main__":
    FinanceTracker().run()

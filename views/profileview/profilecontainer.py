from kivy.properties import StringProperty
from kivymd.uix.card.card import MDCard


class ProfileContainer(MDCard):
    image = StringProperty()
    email_address  = StringProperty()
    name = StringProperty()
    focus_behavior = False

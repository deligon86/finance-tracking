import re
import logging
from kivymd.app import MDApp
from .logger import setup_logger

def get_running_app():
    return MDApp.get_running_app()


def format_string(string_value: str):
    pattern = r'[^\w]'
    value = re.sub(pattern, "", string_value)
    return value


logger = setup_logger()

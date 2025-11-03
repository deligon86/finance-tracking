import logging
from logging.handlers import RotatingFileHandler


def setup_logger():
    logger = logging.getLogger("ReloAssistant")
    logger.setLevel(logging.DEBUG)
    fh = RotatingFileHandler("assistant.log")
    fh.setLevel(logging.DEBUG)
    formatter = logging.Formatter('[%(asctime)s] [%(levelname)s]  %(message)s')
    fh.setFormatter(formatter)
    logger.addHandler(fh)
    return logger

"""
Exceptions
"""


class BaseCustomExemption(Exception):

    def __init__(self, message, value=None):
        self.value = value
        #super(self).__init__(message)


class TableRowMismatchError(BaseCustomExemption):

    def __str__(self):
        if self.value is not None:
            return f"TableRowMismatchError: {self.args[0]} row should have {self.args[1]} columns"
        else:
            return f"TableRowMismatchError: {self.args[0]}"


class DatabaseTableCreateError(BaseCustomExemption):

    def __str__(self):
        return f"DatabaseTableCreateError: {self.args[0]}"



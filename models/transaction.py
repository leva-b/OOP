from datetime import datetime


class Transaction:

    def __init__(self, source, target, amount):

        self.source = source
        self.target = target
        self.amount = amount

        self.date = datetime.now()

    def __str__(self):

        source = self.source.id if self.source else "SYSTEM"
        target = self.target.id if self.target else "SYSTEM"

        return f"{self.date} | {source} -> {target} | {self.amount}"
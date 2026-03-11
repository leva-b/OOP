from core.exceptions import AccountBlockedException


class Account:

    def __init__(self, account_id, owner, bank):

        self.id = account_id
        self.owner = owner
        self.bank = bank

        self.balance = 0
        self.blocked = False

        self.transactions = []

    def deposit(self, amount):

        self.balance += amount

    def withdraw(self, amount):

        if self.blocked:
            raise AccountBlockedException()

        self.balance -= amount

    def block(self):

        self.blocked = True

    def unblock(self):

        self.blocked = False

    def add_transaction(self, transaction):

        self.transactions.append(transaction)

    def __str__(self):

        return f"Account {self.id} | balance={self.balance}"
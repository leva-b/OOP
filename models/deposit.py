from core.exceptions import AccountBlockedException
class Deposit:

    def __init__(self, deposit_id, owner, rate=0.05):
        self.id = deposit_id
        self.owner = owner

        self.balance = 0
        self.rate = rate

        self.blocked = False

    def add_money(self, amount):
        if self.blocked:
            raise AccountBlockedException()

        self.balance += amount

    def accumulate(self):
        profit = self.balance * self.rate

        self.balance += profit
        return profit

    def block(self):
        self.blocked = True

    def unblock(self):
        self.blocked = False

    def __str__(self):
        return f"Deposit {self.id} | balance={self.balance}"
class TransactionRepository:

    def __init__(self):

        self.transactions = []

    def add(self, transaction):

        self.transactions.append(transaction)

    def get_all(self):

        return self.transactions

    def get_by_account(self, account):

        result = []

        for t in self.transactions:

            if t.source == account or t.target == account:
                result.append(t)

        return result
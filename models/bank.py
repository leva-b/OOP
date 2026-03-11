class Bank:

    def __init__(self, bank_id: int, name: str):

        self.id = bank_id
        self.name = name

        self.accounts = []

    def add_account(self, account):

        self.accounts.append(account)

    def __str__(self):

        return f"{self.id} | {self.name}"
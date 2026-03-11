class AccountRepository:

    def __init__(self):

        self.accounts = []

    def add(self, account):

        self.accounts.append(account)

    def get_by_id(self, account_id):

        for a in self.accounts:

            if a.id == account_id:
                return a

        return None

    def get_by_client(self, client):

        return [a for a in self.accounts if a.owner == client]

    def get_all(self):

        return self.accounts
class DepositRepository:

    def __init__(self):

        self.deposits = []

    def add(self, deposit):

        self.deposits.append(deposit)

    def get_by_id(self, deposit_id):

        for d in self.deposits:

            if d.id == deposit_id:
                return d

        return None

    def get_by_client(self, client):

        return [d for d in self.deposits if d.owner == client]

    def get_all(self):

        return self.deposits
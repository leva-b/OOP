class BankRepository:

    def __init__(self):

        self.banks = []

    def add(self, bank):

        self.banks.append(bank)

    def get_by_id(self, bank_id):

        for b in self.banks:

            if b.id == bank_id:
                return b

        return None

    def get_all(self):

        return self.banks
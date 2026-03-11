class EnterpriseRepository:

    def __init__(self):

        self.enterprises = []

    def add(self, enterprise):

        self.enterprises.append(enterprise)

    def get_by_id(self, enterprise_id):

        for e in self.enterprises:

            if e.id == enterprise_id:
                return e

        return None

    def get_all(self):

        return self.enterprises
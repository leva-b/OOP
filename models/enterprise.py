class Enterprise:

    def __init__(self, enterprise_id, name):

        self.id = enterprise_id
        self.name = name

        self.employees = []

    def add_employee(self, client):

        if client not in self.employees:
            self.employees.append(client)

    def remove_employee(self, client):

        if client in self.employees:
            self.employees.remove(client)

    def __str__(self):

        return f"{self.id} | {self.name}"
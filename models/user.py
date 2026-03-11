from core.enums import Role

class User:

    def __init__(self, user_id, name, login, password, role: Role):

        self.id = user_id
        self.name = name
        self.login = login
        self.password = password
        self.role = role

    def check_password(self, password):

        return self.password == password

    def __str__(self):

        return f"{self.id} | {self.name} | {self.role.value}"
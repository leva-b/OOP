from models.user import User
from core.enums import Role


class Client(User):

    def __init__(self, user_id, name, login, password):

        super().__init__(user_id, name, login, password, Role.CLIENT)

        self.accounts = []
        self.deposits = []
        self.enterprises = []

        self.approved = False

    def approve(self):

        self.approved = True
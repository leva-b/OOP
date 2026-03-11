from models.user import User
from core.enums import Role


class Manager(User):

    def __init__(self, user_id, name, login, password):

        super().__init__(user_id, name, login, password, Role.MANAGER)
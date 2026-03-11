from core.enums import Role
from core.exceptions import AuthException, ClientNotApprovedException
from models.client import Client

class AuthService:

    def __init__(self, user_repo, logger):

        self.user_repo = user_repo
        self.logger = logger

        self.id_counter = 1000

    def login(self, login, password):

        user = self.user_repo.get_by_login(login)

        if not user or not user.check_password(password):
            raise AuthException()
        if user.role == Role.CLIENT and not user.approved:
            raise ClientNotApprovedException("Your registration is pending manager approval")
        return user

    def register_client(self, name, login, password):

        client = Client(self.id_counter, name, login, password)

        self.id_counter += 1

        self.user_repo.add(client)

        self.logger.log("Client registered", client.name)

        return client
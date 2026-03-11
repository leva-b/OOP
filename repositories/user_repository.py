class UserRepository:

    def __init__(self):

        self.users = []

    def add(self, user):

        self.users.append(user)

    def get_by_login(self, login):

        for u in self.users:

            if u.login == login:
                return u

        return None

    def get_by_id(self, user_id):

        for u in self.users:

            if u.id == user_id:
                return u

        return None

    def get_all(self):

        return self.users
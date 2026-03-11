class TransactionService:

    def __init__(self, transaction_repo):

        self.transaction_repo = transaction_repo

    def get_account_history(self, account):

        return self.transaction_repo.get_by_account(account)
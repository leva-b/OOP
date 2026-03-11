from core.enums import Role

class AdminService:
    def __init__(self, logger, user_repo, account_repo, deposit_repo, transaction_repo, salary_repo):
        self.logger = logger
        self.user_repo = user_repo
        self.account_repo = account_repo
        self.deposit_repo = deposit_repo
        self.transaction_repo = transaction_repo
        self.salary_repo = salary_repo

    def show_logs(self):
        self.logger.print_logs()

    def cancel_client_actions(self, client_id, admin):
        client = self.user_repo.get_by_id(client_id)
        if not client or client.role != Role.CLIENT:
            raise ValueError("Client not found")

        for acc in client.accounts:
            acc.block()
        for dep in client.deposits:
            dep.block()

        for req in self.salary_repo.get_all():
            if req.client == client and not req.approved:
                self.salary_repo.requests.remove(req)

        self.logger.log(f"All actions for client {client.name} cancelled", admin.name)

    def cancel_last_transaction(self, admin):
        transactions = self.transaction_repo.get_all()
        if not transactions:
            raise ValueError("No transactions to cancel")

        t = transactions[-1]
        if t.source and t.target:
            t.source.deposit(t.amount)
            t.target.withdraw(t.amount)
            self.transaction_repo.transactions.remove(t)
            self.logger.log(f"Last transaction cancelled", admin.name)
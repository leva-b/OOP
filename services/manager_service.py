class ManagerService:
    def __init__(self, account_repo, deposit_repo, transaction_service, logger):
        self.account_repo = account_repo
        self.deposit_repo = deposit_repo
        self.transaction_service = transaction_service
        self.logger = logger

    def approve_client(self, client, manager):
        if client.approved:
            raise ValueError("Client already approved")
        client.approve()
        self.logger.log(f"Client {client.name} approved by {manager.name}", manager.name)

    def block_account(self, account_id, manager):
        account = self.account_repo.get_by_id(account_id)
        if not account:
            raise ValueError("Account not found")
        account.block()
        self.logger.log(f"Account {account.id} blocked by {manager.name}", manager.name)

    def unblock_account(self, account_id, manager):
        account = self.account_repo.get_by_id(account_id)
        if not account:
            raise ValueError("Account not found")
        account.unblock()
        self.logger.log(f"Account {account.id} unblocked by {manager.name}", manager.name)

    def block_deposit(self, deposit_id, manager):
        deposit = self.deposit_repo.get_by_id(deposit_id)
        if not deposit:
            raise ValueError("Deposit not found")
        deposit.block()
        self.logger.log(f"Deposit {deposit.id} blocked by {manager.name}", manager.name)

    def unblock_deposit(self, deposit_id, manager):
        deposit = self.deposit_repo.get_by_id(deposit_id)
        if not deposit:
            raise ValueError("Deposit not found")
        deposit.unblock()
        self.logger.log(f"Deposit {deposit.id} unblocked by {manager.name}", manager.name)

    def get_client_account_history(self, client_id, manager):
        # Find all accounts of client
        accounts = [a for a in self.account_repo.get_all() if a.owner.id == client_id]
        history = []
        for acc in accounts:
            history.extend(self.transaction_service.get_account_history(acc.id))
        return history
from models.deposit import Deposit
from models.transaction import Transaction
from core.exceptions import DepositBlockedException, InsufficientFundsException, ClientNotApprovedException, \
    AuthorizationException, AccountBlockedException


class DepositService:
    def __init__(self, deposit_repo, account_repo, transaction_repo, logger):
        self.deposit_repo = deposit_repo
        self.account_repo = account_repo
        self.transaction_repo = transaction_repo
        self.logger = logger
        self.deposit_id = 1

    def create_deposit(self, client):
        if not client.approved:
            raise ClientNotApprovedException()

        d = Deposit(self.deposit_id, client)
        self.deposit_id += 1
        self.deposit_repo.add(d)
        client.deposits.append(d)
        self.logger.log(f"Deposit opened for {client.name}", client.name)
        return d

    def close_deposit(self, deposit_id, client, account_id=None):
        dep = self.deposit_repo.get_by_id(deposit_id)
        if not dep or dep.owner != client or dep.blocked:
            raise ValueError("Invalid deposit")

        if dep.balance > 0 and account_id:
            acc = self.account_repo.get_by_id(account_id)
            if not acc or acc.owner != client or acc.blocked:
                raise ValueError("Invalid account")

            acc.deposit(dep.balance)
            self.transaction_repo.add(Transaction(dep, acc, dep.balance))
            dep.balance = 0

        dep.blocked = True
        self.logger.log(f"Deposit {dep.id} closed", client.name)

    def transfer_from_account(self, acc_id, dep_id, amount, client):
        acc = self.account_repo.get_by_id(acc_id)
        dep = self.deposit_repo.get_by_id(dep_id)

        if not acc or not dep or acc.owner != client or dep.owner != client:
            raise ValueError("Invalid account or deposit")
        if acc.blocked or dep.blocked:
            raise AccountBlockedException("Account or deposit is blocked")
        if acc.balance < amount:
            raise InsufficientFundsException()

        acc.withdraw(amount)
        dep.add_money(amount)
        self.transaction_repo.add(Transaction(acc, dep, amount))
        self.logger.log(f"Transferred {amount} to deposit", client.name)

    def transfer_to_account(self, dep_id, acc_id, amount, client):
        dep = self.deposit_repo.get_by_id(dep_id)
        acc = self.account_repo.get_by_id(acc_id)

        if not dep or not acc or dep.owner != client or acc.owner != client:
            raise ValueError("Invalid deposit or account")
        if dep.blocked or acc.blocked:
            raise AccountBlockedException("Deposit or account is blocked")
        if dep.balance < amount:
            raise InsufficientFundsException()

        dep.balance -= amount
        acc.deposit(amount)
        self.transaction_repo.add(Transaction(dep, acc, amount))
        self.logger.log(f"Transferred {amount} from deposit", client.name)

    def accumulate_deposit(self, deposit_id, client):
        deposit = self.deposit_repo.get_by_id(deposit_id)
        if not deposit:
            raise ValueError("Deposit not found")

        if deposit.owner != client:
            raise AuthorizationException("Not your deposit")

        if deposit.blocked:
            raise DepositBlockedException()

        profit = deposit.accumulate()
        self.logger.log(f"Deposit {deposit.id} accumulated {profit}", client.name)
        return profit
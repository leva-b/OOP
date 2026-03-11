from core.enums import Role
from models.account import Account
from models.transaction import Transaction
from core.exceptions import InsufficientFundsException, AccountBlockedException, ClientNotApprovedException, \
AuthorizationException


class AccountService:
    def __init__(self, account_repo, bank_repo, transaction_repo, logger):
        self.account_repo = account_repo
        self.bank_repo = bank_repo
        self.transaction_repo = transaction_repo
        self.logger = logger
        self.account_id = 1

    def open_account(self, client, bank_id):
        if not client.approved:
            raise ClientNotApprovedException()

        bank = self.bank_repo.get_by_id(bank_id)
        if not bank:
            raise ValueError("Bank not found")

        acc = Account(self.account_id, client, bank)
        self.account_id += 1
        self.account_repo.add(acc)
        bank.add_account(acc)
        client.accounts.append(acc)
        self.logger.log(f"Account opened for {client.name}", client.name)
        return acc

    def close_account(self, account_id, client, target_id=None):
        acc = self.account_repo.get_by_id(account_id)
        if not acc or acc.owner != client or acc.blocked:
            raise ValueError("Invalid account")

        if acc.balance > 0 and target_id:
            target = self.account_repo.get_by_id(target_id)
            if not target or target.owner != client or target.blocked:
                raise ValueError("Invalid target account")

            target.deposit(acc.balance)
            self.transaction_repo.add(Transaction(acc, target, acc.balance))
            acc.balance = 0

        acc.blocked = True
        self.logger.log(f"Account {acc.id} closed", client.name)

    def transfer(self, source_id, target_id, amount, client=None):
        source = self.account_repo.get_by_id(source_id)
        target = self.account_repo.get_by_id(target_id)

        if not source or not target:
            raise ValueError("Account not found")

        if client and source.owner != client:
            raise AuthorizationException("Not your account")

        if source.blocked:
            raise AccountBlockedException()

        if source.balance < amount:
            raise InsufficientFundsException()

        source.withdraw(amount)
        target.deposit(amount)

        t = Transaction(source, target, amount)
        self.transaction_repo.add(t)
        source.add_transaction(t)
        target.add_transaction(t)

        self.logger.log(f"Transfer {amount} from {source.id} to {target.id}",
                        client.name if client else "SYSTEM")
        return t

    def get_account_history(self, account_id, client=None):
        account = self.account_repo.get_by_id(account_id)
        if not account:
            raise ValueError("Account not found")

        if client and account.owner != client:
            # For manager, allow viewing any account
            if client.role != Role.MANAGER:
                raise AuthorizationException("Not your account")

        return self.transaction_repo.get_by_account(account)
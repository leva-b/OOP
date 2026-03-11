from core.logger import Logger

from repositories.user_repository import UserRepository
from repositories.bank_repository import BankRepository
from repositories.account_repository import AccountRepository
from repositories.deposit_repository import DepositRepository
from repositories.enterprise_repository import EnterpriseRepository
from repositories.salary_request_repository import SalaryRequestRepository
from repositories.transaction_repository import TransactionRepository

from services.auth_service import AuthService
from services.account_service import AccountService
from services.deposit_service import DepositService
from services.transaction_service import TransactionService
from services.enterprise_service import EnterpriseService
from services.salary_service import SalaryService
from services.manager_service import ManagerService
from services.admin_service import AdminService

from models.manager import Manager
from models.admin import Admin
from models.bank import Bank
from models.enterprise import Enterprise

from ui.cli import CLI


# app.py (исправленный)
def main():
    logger = Logger()

    user_repo = UserRepository()
    bank_repo = BankRepository()
    account_repo = AccountRepository()
    deposit_repo = DepositRepository()
    enterprise_repo = EnterpriseRepository()
    salary_repo = SalaryRequestRepository()
    transaction_repo = TransactionRepository()

    auth_service = AuthService(user_repo, logger)

    account_service = AccountService(
        account_repo,
        bank_repo,
        transaction_repo,
        logger
    )

    deposit_service = DepositService(
        deposit_repo,
        account_repo,
        transaction_repo,
        logger
    )

    transaction_service = TransactionService(transaction_repo)

    enterprise_service = EnterpriseService(
        enterprise_repo,
        logger
    )

    salary_service = SalaryService(
        salary_repo,
        enterprise_repo,
        account_service,
        transaction_repo,
        logger
    )

    # Inject account_service into salary_service
    salary_service.account_service = account_service

    manager_service = ManagerService(
        account_repo,
        deposit_repo,
        transaction_service,
        logger
    )

    admin_service = AdminService(
        logger,
        user_repo,
        account_repo,
        deposit_repo,
        transaction_repo
    )

    # Create test data
    manager = Manager(1, "Manager", "manager", "123")
    admin = Admin(2, "Admin", "admin", "123")

    user_repo.add(manager)
    user_repo.add(admin)

    bank_repo.add(Bank(1, "Bank A"))
    bank_repo.add(Bank(2, "Bank B"))

    enterprise_repo.add(Enterprise(1, "Google"))
    enterprise_repo.add(Enterprise(2, "Amazon"))

    cli = CLI(
        auth_service,
        account_service,
        deposit_service,
        transaction_service,
        enterprise_service,
        salary_service,
        manager_service,
        admin_service,
        bank_repo,
        enterprise_repo,
        user_repo
    )

    cli.start()


if __name__ == "__main__":

    main()
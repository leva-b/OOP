from models.salary_request import SalaryRequest
from core.exceptions import ClientNotApprovedException, RequestAlreadyProcessedException, AuthorizationException


class SalaryService:
    def __init__(self, salary_repo, enterprise_repo, account_service, transaction_repo, logger):
        self.salary_repo = salary_repo
        self.enterprise_repo = enterprise_repo
        self.account_service = account_service
        self.transaction_repo = transaction_repo
        self.logger = logger
        self.request_id = 1

    def create_request(self, client, enterprise_id):
        if not client.approved:
            raise ClientNotApprovedException()

        enterprise = self.enterprise_repo.get_by_id(enterprise_id)
        if not enterprise:
            raise ValueError("Enterprise not found")

        # Check if already employee
        if client in enterprise.employees:
            raise ValueError("Already employee of this enterprise")

        r = SalaryRequest(self.request_id, client, enterprise)
        self.request_id += 1
        self.salary_repo.add(r)

        self.logger.log(f"Salary request from {client.name} to {enterprise.name}", client.name)
        return r

    def approve_request(self, request, manager):
        if request.approved:
            raise RequestAlreadyProcessedException()

        request.approve()
        # Automatically add client to enterprise when approved
        request.enterprise.add_employee(request.client)
        request.client.enterprises.append(request.enterprise)

        self.logger.log(f"Salary request {request.id} approved by {manager.name}", manager.name)

    def pay_salary(self, client, account_id, amount):
        """Pay salary to client"""
        if not client.approved:
            raise ClientNotApprovedException()

        # Check if client has approved salary requests
        requests = [r for r in self.salary_repo.get_all()
                    if r.client == client and r.approved]
        if not requests:
            raise ValueError("No approved salary requests")

        # Find account
        account = self.account_service.account_repo.get_by_id(account_id)
        if not account or account.owner != client or account.blocked:
            raise ValueError("Invalid account")

        # Pay salary
        account.deposit(amount)
        self.transaction_repo.add(Transaction(None, account, amount))
        self.logger.log(f"Salary {amount} paid to {client.name}", client.name)
from core.exceptions import ClientNotApprovedException

class EnterpriseService:
    def __init__(self, enterprise_repo, logger):
        self.enterprise_repo = enterprise_repo
        self.logger = logger

    def get_all_enterprises(self):
        return self.enterprise_repo.get_all()

    def get_enterprise_with_employees(self, enterprise_id, manager):
        enterprise = self.enterprise_repo.get_by_id(enterprise_id)
        if not enterprise:
            raise ValueError("Enterprise not found")

        result = f"Enterprise: {enterprise.name}\nEmployees:"
        for emp in enterprise.employees:
            result += f"\n  - {emp.name} (ID: {emp.id})"
        return result

    def add_employee(self, enterprise_id, client, manager):
        enterprise = self.enterprise_repo.get_by_id(enterprise_id)
        if not enterprise:
            raise ValueError("Enterprise not found")

        if not client.approved:
            raise ClientNotApprovedException()

        enterprise.add_employee(client)
        client.enterprises.append(enterprise)

        self.logger.log(f"{client.name} added to {enterprise.name} by {manager.name}", manager.name)

    def remove_employee(self, enterprise_id, client, manager):
        enterprise = self.enterprise_repo.get_by_id(enterprise_id)
        if not enterprise:
            raise ValueError("Enterprise not found")

        enterprise.remove_employee(client)
        if enterprise in client.enterprises:
            client.enterprises.remove(enterprise)

        self.logger.log(f"{client.name} removed from {enterprise.name} by {manager.name}", manager.name)
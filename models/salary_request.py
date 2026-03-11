class SalaryRequest:

    def __init__(self, request_id, client, enterprise):

        self.id = request_id
        self.client = client
        self.enterprise = enterprise

        self.approved = False

    def approve(self):

        self.approved = True

    def __str__(self):

        status = "APPROVED" if self.approved else "PENDING"

        return f"{self.id} | {self.client.name} | {self.enterprise.name} | {status}"
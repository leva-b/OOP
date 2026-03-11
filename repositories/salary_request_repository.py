class SalaryRequestRepository:

    def __init__(self):

        self.requests = []

    def add(self, request):

        self.requests.append(request)

    def get_by_id(self, request_id):

        for r in self.requests:

            if r.id == request_id:
                return r

        return None

    def get_all(self):

        return self.requests
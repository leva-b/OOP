class FinanceException(Exception):

    def __init__(self, message="Finance system error"):
        self.message = message
        super().__init__(message)

    def __str__(self):
        return f"[FinanceException] {self.message}"


class AuthException(FinanceException):

    def __init__(self, message="Authentication failed"):
        super().__init__(message)


class AuthorizationException(FinanceException):

    def __init__(self, message="Access denied"):
        super().__init__(message)


class ValidationException(FinanceException):

    def __init__(self, message="Validation error"):
        super().__init__(message)


class AccountBlockedException(FinanceException):

    def __init__(self):
        super().__init__("Account is blocked")


class InsufficientFundsException(FinanceException):

    def __init__(self):
        super().__init__("Insufficient funds")


class ClientNotApprovedException(FinanceException):

    def __init__(self, message="Client is not approved by manager"):
        super().__init__(message)

# core/exceptions.py (дополнение)
class DepositBlockedException(FinanceException):
    def __init__(self):
        super().__init__("Deposit is blocked")

class RequestAlreadyProcessedException(FinanceException):
    def __init__(self):
        super().__init__("Request already processed")
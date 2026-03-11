from core.enums import Role
from core.exceptions import *


class CLI:
    def __init__(self,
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
                 user_repo):

        self.auth_service = auth_service
        self.account_service = account_service
        self.deposit_service = deposit_service
        self.transaction_service = transaction_service
        self.enterprise_service = enterprise_service
        self.salary_service = salary_service
        self.manager_service = manager_service
        self.admin_service = admin_service

        self.bank_repo = bank_repo
        self.enterprise_repo = enterprise_repo
        self.user_repo = user_repo

    def validate_input(self, prompt, input_type=str, required=True):
        while True:
            value = input(prompt).strip()
            if not value and required:
                print("Field is required")
                continue
            try:
                return input_type(value) if value else None
            except ValueError:
                print(f"Invalid input. Expected {input_type.__name__}")

    def start(self):
        while True:
            print("\n===== FINANCE SYSTEM =====")
            print("1 Login")
            print("2 Register")
            print("0 Exit")

            choice = self.validate_input("> ", str)

            if choice == "1":
                login = self.validate_input("login: ", str)
                password = self.validate_input("password: ", str)

                try:
                    user = self.auth_service.login(login, password)
                    if user.role == Role.CLIENT:
                        self.client_menu(user)
                    elif user.role == Role.MANAGER:
                        self.manager_menu(user)
                    elif user.role == Role.ADMIN:
                        self.admin_menu(user)
                except ClientNotApprovedException as e:
                    print(f"Access denied: {e}")
                except AuthException as e:
                    print(f"Login failed: {e}")
                except Exception as e:
                    print(f"Error: {e}")

            elif choice == "2":
                name = self.validate_input("name: ", str)
                login = self.validate_input("login: ", str)
                password = self.validate_input("password: ", str)

                try:
                    self.auth_service.register_client(name, login, password)
                    print("Registered successfully. Wait for manager approval.")
                except Exception as e:
                    print(f"Registration failed: {e}")

            elif choice == "0":
                break

    def client_menu(self, client):
        while True:
            print("\n" + "=" * 50)
            print(f"CLIENT: {client.name} (ID: {client.id})")
            print(f"STATUS: {'APPROVED' if client.approved else 'PENDING APPROVAL'}")

            print("\n--- CLIENT MENU ---")
            print("1  View all banks")
            print("2  My accounts")
            print("3  My deposits")
            print("4  My enterprises")
            print("5  Open account")
            print("6  Close account")
            print("7  Transfer between accounts")
            print("8  Transfer to deposit")
            print("9  Transfer from deposit")
            print("10 Account history")
            print("11 Open deposit")
            print("12 Close deposit")
            print("13 Accumulate deposit interest")
            print("14 Submit salary request")
            print("15 Receive salary")
            print("16 View salary requests status")
            print("0  Logout")

            c = self.validate_input("> ", str)

            try:
                if c == "1":
                    print("\n--- ALL BANKS ---")
                    for b in self.bank_repo.get_all():
                        print(f"  ID: {b.id} | {b.name}")

                elif c == "2":
                    print("\n--- MY ACCOUNTS ---")
                    if client.accounts:
                        for a in client.accounts:
                            status = "BLOCKED" if a.blocked else "ACTIVE"
                            print(f"  ID: {a.id} | Balance: {a.balance} | {status} | Bank: {a.bank.name}")
                    else:
                        print("  No accounts")

                elif c == "3":
                    print("\n--- MY DEPOSITS ---")
                    if client.deposits:
                        for d in client.deposits:
                            status = "BLOCKED" if d.blocked else "ACTIVE"
                            print(f"  ID: {d.id} | Balance: {d.balance} | Rate: {d.rate * 100}% | {status}")
                    else:
                        print("  No deposits")

                elif c == "4":
                    print("\n--- MY ENTERPRISES ---")
                    if client.enterprises:
                        for e in client.enterprises:
                            print(f"  • {e.name} (ID: {e.id})")
                    else:
                        print("  Not affiliated with any enterprises")

                    print("\n--- ALL ENTERPRISES ---")
                    for e in self.enterprise_repo.get_all():
                        print(f"  ID: {e.id} | {e.name}")

                elif c == "5":
                    if not client.approved:
                        print("You are not approved by manager yet")
                        continue

                    print("\n--- AVAILABLE BANKS ---")
                    for b in self.bank_repo.get_all():
                        print(f"  ID: {b.id} | {b.name}")

                    bank_id = self.validate_input("bank id: ", int)
                    acc = self.account_service.open_account(client, bank_id)
                    print(f"Account opened! ID: {acc.id}")

                elif c == "6":
                    if not client.approved:
                        print("You are not approved by manager yet")
                        continue

                    if not client.accounts:
                        print("No accounts to close")
                        continue

                    print("\n--- YOUR ACCOUNTS ---")
                    active = [a for a in client.accounts if not a.blocked]
                    for a in active:
                        print(f"  ID: {a.id} | Balance: {a.balance}")

                    if not active:
                        print("No active accounts to close")
                        continue

                    acc_id = self.validate_input("account ID to close: ", int)

                    account = self.account_service.account_repo.get_by_id(acc_id)
                    if account and account.balance > 0:
                        print(f"Account has balance: {account.balance}")
                        print("\nOther accounts:")
                        others = [a for a in active if a.id != acc_id]
                        for a in others:
                            print(f"  ID: {a.id}")

                        if others:
                            target_id = self.validate_input("transfer money to account ID: ", int)
                            self.account_service.close_account(acc_id, client, target_id)
                        else:
                            print("No other accounts to transfer money to")
                            continue
                    else:
                        self.account_service.close_account(acc_id, client)

                    print("Account closed")

                elif c == "7":
                    if not client.approved:
                        print("You are not approved by manager yet")
                        continue

                    if len(client.accounts) < 2:
                        print("You need at least 2 accounts")
                        continue

                    print("\n--- YOUR ACCOUNTS ---")
                    active = [a for a in client.accounts if not a.blocked]
                    for a in active:
                        print(f"  ID: {a.id} | Balance: {a.balance}")

                    if len(active) < 2:
                        print("Not enough active accounts")
                        continue

                    source = self.validate_input("from account ID: ", int)
                    target = self.validate_input("to account ID: ", int)
                    amount = self.validate_input("amount: ", float)

                    self.account_service.transfer(source, target, amount, client)
                    print("Transfer completed")

                elif c == "8":
                    if not client.approved:
                        print("You are not approved by manager yet")
                        continue

                    if not client.accounts or not client.deposits:
                        print("You need both accounts and deposits")
                        continue

                    print("\n--- YOUR ACCOUNTS ---")
                    accounts = [a for a in client.accounts if not a.blocked]
                    for a in accounts:
                        print(f"  Account {a.id}: {a.balance}")

                    print("\n--- YOUR DEPOSITS ---")
                    deposits = [d for d in client.deposits if not d.blocked]
                    for d in deposits:
                        print(f"  Deposit {d.id}: {d.balance}")

                    acc_id = self.validate_input("from account ID: ", int)
                    dep_id = self.validate_input("to deposit ID: ", int)
                    amount = self.validate_input("amount: ", float)

                    self.deposit_service.transfer_from_account(acc_id, dep_id, amount, client)
                    print("Transfer completed")

                elif c == "9":
                    if not client.approved:
                        print("You are not approved by manager yet")
                        continue

                    if not client.deposits or not client.accounts:
                        print("You need both deposits and accounts")
                        continue

                    print("\n--- YOUR DEPOSITS ---")
                    deposits = [d for d in client.deposits if not d.blocked]
                    for d in deposits:
                        print(f"  Deposit {d.id}: {d.balance}")

                    print("\n--- YOUR ACCOUNTS ---")
                    accounts = [a for a in client.accounts if not a.blocked]
                    for a in accounts:
                        print(f"  Account {a.id}: {a.balance}")

                    dep_id = self.validate_input("from deposit ID: ", int)
                    acc_id = self.validate_input("to account ID: ", int)
                    amount = self.validate_input("amount: ", float)

                    self.deposit_service.transfer_to_account(dep_id, acc_id, amount, client)
                    print("Transfer completed")

                elif c == "10":
                    if not client.accounts:
                        print("No accounts")
                        continue

                    print("\n--- YOUR ACCOUNTS ---")
                    for a in client.accounts:
                        print(f"  ID: {a.id}")

                    acc_id = self.validate_input("account ID: ", int)
                    history = self.account_service.get_account_history(acc_id, client)

                    print(f"\n--- ACCOUNT {acc_id} HISTORY ---")
                    if history:
                        for t in history:
                            source = t.source.id if t.source else "EXTERNAL"
                            target = t.target.id if t.target else "EXTERNAL"
                            print(f"  {t.date} | {source} -> {target} | {t.amount}")
                    else:
                        print("  No transactions")

                elif c == "11":
                    if not client.approved:
                        print("You are not approved by manager yet")
                        continue

                    d = self.deposit_service.create_deposit(client)
                    print(f"Deposit opened! ID: {d.id}, Rate: {d.rate * 100}%")

                elif c == "12":
                    if not client.approved:
                        print("You are not approved by manager yet")
                        continue

                    if not client.deposits:
                        print("No deposits")
                        continue

                    print("\n--- YOUR DEPOSITS ---")
                    active = [d for d in client.deposits if not d.blocked]
                    for d in active:
                        print(f"  ID: {d.id} | Balance: {d.balance}")

                    if not active:
                        print("No active deposits")
                        continue

                    dep_id = self.validate_input("deposit ID to close: ", int)

                    deposit = self.deposit_service.deposit_repo.get_by_id(dep_id)
                    if deposit and deposit.balance > 0:
                        print(f"Deposit has balance: {deposit.balance}")
                        print("\nYour accounts:")
                        accounts = [a for a in client.accounts if not a.blocked]
                        for a in accounts:
                            print(f"  ID: {a.id}")

                        if accounts:
                            acc_id = self.validate_input("transfer money to account ID: ", int)
                            self.deposit_service.close_deposit(dep_id, client, acc_id)
                        else:
                            print("No accounts to transfer money to")
                            continue
                    else:
                        self.deposit_service.close_deposit(dep_id, client)

                    print("Deposit closed")

                elif c == "13":
                    if not client.approved:
                        print("You are not approved by manager yet")
                        continue

                    if not client.deposits:
                        print("No deposits")
                        continue

                    print("\n--- YOUR DEPOSITS ---")
                    active = [d for d in client.deposits if not d.blocked]
                    for d in active:
                        print(f"  ID: {d.id} | Balance: {d.balance}")

                    if not active:
                        print("No active deposits")
                        continue

                    dep_id = self.validate_input("deposit ID: ", int)
                    profit = self.deposit_service.accumulate_deposit(dep_id, client)
                    print(f"Interest accumulated: {profit}")

                elif c == "14":
                    if not client.approved:
                        print("You are not approved by manager yet")
                        continue

                    print("\n--- AVAILABLE ENTERPRISES ---")
                    for e in self.enterprise_repo.get_all():
                        print(f"  ID: {e.id} | {e.name}")

                    ent_id = self.validate_input("enterprise ID: ", int)
                    request = self.salary_service.create_request(client, ent_id)
                    print(f"Request created! ID: {request.id}")

                elif c == "15":
                    if not client.approved:
                        print("You are not approved by manager yet")
                        continue

                    requests = [r for r in self.salary_service.salary_repo.get_all()
                                if r.client == client and r.approved]

                    if not requests:
                        print("No approved salary requests")
                        continue

                    print("\n--- APPROVED REQUESTS ---")
                    for r in requests:
                        print(f"  Request {r.id} | {r.enterprise.name}")

                    if not client.accounts:
                        print("No accounts to receive salary")
                        continue

                    print("\n--- YOUR ACCOUNTS ---")
                    active = [a for a in client.accounts if not a.blocked]
                    for a in active:
                        print(f"  ID: {a.id} | Balance: {a.balance}")

                    if not active:
                        print("No active accounts")
                        continue

                    acc_id = self.validate_input("account ID for salary: ", int)
                    amount = self.validate_input("salary amount: ", float)

                    self.salary_service.pay_salary(client, acc_id, amount)
                    print(f"Salary {amount} deposited!")

                elif c == "16":
                    requests = self.salary_service.salary_repo.get_all()
                    client_requests = [r for r in requests if r.client == client]

                    if client_requests:
                        print("\n--- MY REQUESTS ---")
                        for r in client_requests:
                            status = "APPROVED" if r.approved else "PENDING"
                            print(f"  Request {r.id} | {r.enterprise.name} | {status}")
                    else:
                        print("  No requests")

                elif c == "0":
                    break

            except Exception as e:
                print(f"Error: {e}")

    def manager_menu(self, manager):
        while True:
            print("\n--- MANAGER MENU ---")
            print("1 Approve client")
            print("2 View all enterprises with employees")
            print("3 Add client to enterprise")
            print("4 Remove client from enterprise")
            print("5 View salary requests")
            print("6 Approve salary request")
            print("7 Block account")
            print("8 Unblock account")
            print("9 Block deposit")
            print("10 Unblock deposit")
            print("11 View client account history")
            print("0 Logout")

            c = self.validate_input("> ", str)

            try:
                if c == "1":
                    # Approve client - показываем неподтвержденных клиентов
                    unapproved = [u for u in self.user_repo.get_all()
                                  if u.role == Role.CLIENT and not u.approved]

                    if not unapproved:
                        print("\nNo unapproved clients")
                        continue

                    print("\n--- UNAPPROVED CLIENTS ---")
                    for cl in unapproved:
                        print(f"  ID: {cl.id} | Name: {cl.name} | Login: {cl.login}")

                    client_id = self.validate_input("\nclient ID to approve: ", int)
                    client = self.user_repo.get_by_id(client_id)

                    if client and client.role == Role.CLIENT and not client.approved:
                        self.manager_service.approve_client(client, manager)
                        print(f"Client {client.name} approved!")
                    else:
                        print("Invalid client ID or client already approved")

                elif c == "2":
                    # View all enterprises with employees
                    enterprises = self.enterprise_repo.get_all()

                    if not enterprises:
                        print("\nNo enterprises in system")
                        continue

                    print("\n--- ENTERPRISES WITH EMPLOYEES ---")
                    for e in enterprises:
                        print(f"\nEnterprise ID: {e.id} | Name: {e.name}")
                        if e.employees:
                            for emp in e.employees:
                                print(f"  - Employee: {emp.name} (ID: {emp.id})")
                        else:
                            print("  No employees")

                elif c == "3":
                    # Add client to enterprise - показываем всех клиентов и предприятия
                    clients = [u for u in self.user_repo.get_all() if u.role == Role.CLIENT]
                    enterprises = self.enterprise_repo.get_all()

                    if not clients:
                        print("\nNo clients in system")
                        continue

                    if not enterprises:
                        print("\nNo enterprises in system")
                        continue

                    print("\n--- AVAILABLE CLIENTS ---")
                    for cl in clients:
                        print(f"  ID: {cl.id} | Name: {cl.name} | Approved: {cl.approved}")

                    client_id = self.validate_input("\nclient ID to add: ", int)
                    client = self.user_repo.get_by_id(client_id)

                    if not client or client.role != Role.CLIENT:
                        print("Invalid client ID")
                        continue

                    print("\n--- AVAILABLE ENTERPRISES ---")
                    for e in enterprises:
                        print(f"  ID: {e.id} | Name: {e.name}")

                    enterprise_id = self.validate_input("enterprise ID: ", int)

                    self.enterprise_service.add_employee(enterprise_id, client, manager)
                    print(f"Client {client.name} added to enterprise!")

                elif c == "4":
                    # Remove client from enterprise - показываем клиентов в предприятиях
                    enterprises = self.enterprise_repo.get_all()
                    found = False

                    print("\n--- CLIENTS IN ENTERPRISES ---")
                    for e in enterprises:
                        if e.employees:
                            found = True
                            for emp in e.employees:
                                print(f"  Enterprise: {e.name} (ID: {e.id}) | Client: {emp.name} (ID: {emp.id})")

                    if not found:
                        print("  No clients in any enterprise")
                        continue

                    client_id = self.validate_input("\nclient ID to remove: ", int)
                    enterprise_id = self.validate_input("enterprise ID: ", int)

                    client = self.user_repo.get_by_id(client_id)
                    if not client or client.role != Role.CLIENT:
                        print("Invalid client ID")
                        continue

                    self.enterprise_service.remove_employee(enterprise_id, client, manager)
                    print(f"Client {client.name} removed from enterprise!")

                elif c == "5":
                    # View salary requests - показываем все запросы со статусами
                    requests = self.salary_service.salary_repo.get_all()

                    if not requests:
                        print("\nNo salary requests in system")
                        continue

                    pending = [r for r in requests if not r.approved]
                    approved = [r for r in requests if r.approved]

                    if pending:
                        print("\n--- PENDING SALARY REQUESTS ---")
                        for r in pending:
                            print(
                                f"  ID: {r.id} | Client: {r.client.name} (ID: {r.client.id}) | Enterprise: {r.enterprise.name}")

                    if approved:
                        print("\n--- APPROVED SALARY REQUESTS ---")
                        for r in approved:
                            print(
                                f"  ID: {r.id} | Client: {r.client.name} (ID: {r.client.id}) | Enterprise: {r.enterprise.name}")

                elif c == "6":
                    # Approve salary request - показываем только pending запросы
                    requests = self.salary_service.salary_repo.get_all()
                    pending = [r for r in requests if not r.approved]

                    if not pending:
                        print("\nNo pending salary requests to approve")
                        continue

                    print("\n--- PENDING SALARY REQUESTS ---")
                    for r in pending:
                        print(f"  ID: {r.id} | Client: {r.client.name} | Enterprise: {r.enterprise.name}")

                    request_id = self.validate_input("\nrequest ID to approve: ", int)
                    request = self.salary_service.salary_repo.get_by_id(request_id)

                    if request and not request.approved:
                        self.salary_service.approve_request(request, manager)
                        print(f"Request {request_id} approved!")
                    else:
                        print("Request not found or already approved")

                elif c == "7":
                    # Block account - показываем все активные счета
                    accounts = self.account_service.account_repo.get_all()
                    active_accounts = [a for a in accounts if not a.blocked]

                    if not active_accounts:
                        print("\nNo active accounts to block")
                        continue

                    print("\n--- ACTIVE ACCOUNTS ---")
                    for a in active_accounts:
                        print(
                            f"  ID: {a.id} | Owner: {a.owner.name} (ID: {a.owner.id}) | Balance: {a.balance} | Bank: {a.bank.name}")

                    account_id = self.validate_input("\naccount ID to block: ", int)
                    account = self.account_service.account_repo.get_by_id(account_id)

                    if account and not account.blocked:
                        self.manager_service.block_account(account_id, manager)
                        print(f"Account {account_id} blocked!")
                    else:
                        print("Account not found or already blocked")

                elif c == "8":
                    # Unblock account - показываем только заблокированные счета
                    accounts = self.account_service.account_repo.get_all()
                    blocked_accounts = [a for a in accounts if a.blocked]

                    if not blocked_accounts:
                        print("\nNo blocked accounts to unblock")
                        continue

                    print("\n--- BLOCKED ACCOUNTS ---")
                    for a in blocked_accounts:
                        print(
                            f"  ID: {a.id} | Owner: {a.owner.name} (ID: {a.owner.id}) | Balance: {a.balance} | Bank: {a.bank.name}")

                    account_id = self.validate_input("\naccount ID to unblock: ", int)
                    account = self.account_service.account_repo.get_by_id(account_id)

                    if account and account.blocked:
                        self.manager_service.unblock_account(account_id, manager)
                        print(f"Account {account_id} unblocked!")
                    else:
                        print("Account not found or not blocked")

                elif c == "9":
                    # Block deposit - показываем все активные депозиты
                    deposits = self.deposit_service.deposit_repo.get_all()
                    active_deposits = [d for d in deposits if not d.blocked]

                    if not active_deposits:
                        print("\nNo active deposits to block")
                        continue

                    print("\n--- ACTIVE DEPOSITS ---")
                    for d in active_deposits:
                        print(
                            f"  ID: {d.id} | Owner: {d.owner.name} (ID: {d.owner.id}) | Balance: {d.balance} | Rate: {d.rate * 100}%")

                    deposit_id = self.validate_input("\ndeposit ID to block: ", int)
                    deposit = self.deposit_service.deposit_repo.get_by_id(deposit_id)

                    if deposit and not deposit.blocked:
                        self.manager_service.block_deposit(deposit_id, manager)
                        print(f"Deposit {deposit_id} blocked!")
                    else:
                        print("Deposit not found or already blocked")

                elif c == "10":
                    # Unblock deposit - показываем только заблокированные депозиты
                    deposits = self.deposit_service.deposit_repo.get_all()
                    blocked_deposits = [d for d in deposits if d.blocked]

                    if not blocked_deposits:
                        print("\nNo blocked deposits to unblock")
                        continue

                    print("\n--- BLOCKED DEPOSITS ---")
                    for d in blocked_deposits:
                        print(f"  ID: {d.id} | Owner: {d.owner.name} (ID: {d.owner.id}) | Balance: {d.balance}")

                    deposit_id = self.validate_input("\ndeposit ID to unblock: ", int)
                    deposit = self.deposit_service.deposit_repo.get_by_id(deposit_id)

                    if deposit and deposit.blocked:
                        self.manager_service.unblock_deposit(deposit_id, manager)
                        print(f"Deposit {deposit_id} unblocked!")
                    else:
                        print("Deposit not found or not blocked")

                elif c == "11":
                    # View client account history - показываем всех клиентов
                    clients = [u for u in self.user_repo.get_all() if u.role == Role.CLIENT]

                    if not clients:
                        print("\nNo clients in system")
                        continue

                    print("\n--- CLIENTS ---")
                    for cl in clients:
                        print(f"  ID: {cl.id} | Name: {cl.name}")

                    client_id = self.validate_input("\nclient ID to view history: ", int)
                    client = self.user_repo.get_by_id(client_id)

                    if not client or client.role != Role.CLIENT:
                        print("Invalid client ID")
                        continue

                    # Показываем счета клиента
                    client_accounts = [a for a in self.account_service.account_repo.get_all() if a.owner == client]

                    if not client_accounts:
                        print(f"\nClient {client.name} has no accounts")
                        continue

                    print(f"\n--- ACCOUNTS FOR {client.name} ---")
                    for a in client_accounts:
                        print(f"  Account ID: {a.id} | Balance: {a.balance}")

                    account_id = self.validate_input("account ID to view history: ", int)
                    history = self.manager_service.get_client_account_history(client_id, manager, account_id)

                    print(f"\n--- TRANSACTION HISTORY ---")
                    if history:
                        for t in history:
                            source = t.source.id if t.source else "EXTERNAL"
                            target = t.target.id if t.target else "EXTERNAL"
                            print(f"  {t.date} | {source} -> {target} | {t.amount}")
                    else:
                        print("  No transactions for this account")

                elif c == "0":
                    break

            except Exception as e:
                print(f"Error: {e}")

    def admin_menu(self, admin):
        while True:
            print("\n--- ADMIN MENU ---")
            print("1  Show logs")
            print("2  Show all users")
            print("3  Show all accounts")
            print("4  Show all deposits")
            print("5  Show all transactions")
            print("6  Cancel client actions")
            print("7  Cancel last transaction")
            print("0  Logout")

            c = self.validate_input("> ", str)

            try:
                if c == "1":
                    self.admin_service.show_logs()

                elif c == "2":
                    print("\n--- ALL USERS ---")
                    for u in self.user_repo.get_all():
                        role = u.role.value
                        approved = " (APPROVED)" if hasattr(u, 'approved') and u.approved else ""
                        print(f"  ID: {u.id} | {u.name} | {role}{approved}")

                elif c == "3":
                    print("\n--- ALL ACCOUNTS ---")
                    for a in self.account_service.account_repo.get_all():
                        status = "BLOCKED" if a.blocked else "ACTIVE"
                        print(f"  ID: {a.id} | {a.owner.name} | {a.balance} | {status}")

                elif c == "4":
                    print("\n--- ALL DEPOSITS ---")
                    for d in self.deposit_service.deposit_repo.get_all():
                        status = "BLOCKED" if d.blocked else "ACTIVE"
                        print(f"  ID: {d.id} | {d.owner.name} | {d.balance} | {status}")

                elif c == "5":
                    print("\n--- ALL TRANSACTIONS ---")
                    for t in self.transaction_service.transaction_repo.get_all()[-10:]:
                        source = t.source.id if t.source else "EXTERNAL"
                        target = t.target.id if t.target else "EXTERNAL"
                        print(f"  {t.date} | {source} -> {target} | {t.amount}")

                elif c == "6":
                    print("\n--- CLIENTS ---")
                    for u in self.user_repo.get_all():
                        if u.role == Role.CLIENT:
                            print(f"  ID: {u.id} | {u.name}")

                    client_id = self.validate_input("client ID to cancel actions: ", int)
                    self.admin_service.cancel_client_actions(client_id, admin)
                    print("Client actions cancelled")

                elif c == "7":
                    self.admin_service.cancel_last_transaction(admin)
                    print("Last transaction cancelled")

                elif c == "0":
                    break

            except Exception as e:
                print(f"Error: {e}")
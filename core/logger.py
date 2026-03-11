from datetime import datetime


class Logger:

    def __init__(self):
        self.logs = []

    def log(self, action, user=None):

        time = datetime.now()

        entry = {
            "time": time,
            "user": user,
            "action": action
        }

        self.logs.append(entry)

    def get_logs(self):
        return self.logs

    def print_logs(self):

        print("\n===== SYSTEM LOGS =====")

        for log in self.logs:

            user = log["user"] if log["user"] else "SYSTEM"

            print(
                f"{log['time']} | {user} | {log['action']}"
            )
class AuthController:
    def __init__(self, service):
        self.service = service

    def handle_register(self, username, password):
        return self.service.register(username, password)

    def handle_login(self, username, password):
        return self.service.login(username, password)

    def handle_logout(self, token):
        return self.service.logout(token)

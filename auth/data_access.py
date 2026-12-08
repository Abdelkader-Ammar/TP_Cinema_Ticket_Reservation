ROLE_CLIENT = "client"


class UserRepository:
    """Utilisateurs : seule l'empreinte du mot de passe est stockee."""

    def __init__(self):
        self.users = {}
        self.next_id = 1

    def save(self, username, password_hash, role=ROLE_CLIENT):
        user_id = self.next_id
        self.next_id += 1
        self.users[user_id] = {
            "user_id": user_id,
            "username": username,
            "password_hash": password_hash,
            "role": role,
        }
        return self.users[user_id]

    def get(self, user_id):
        return self.users.get(user_id)

    def get_by_username(self, username):
        for user in self.users.values():
            if user["username"] == username:
                return user
        return None

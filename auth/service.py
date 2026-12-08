import secrets

from auth.data_access import ROLE_CLIENT
from auth.password import hash_password, verify_password


class AuthService:
    def __init__(self, user_repository, session_repository):
        self.users = user_repository
        self.sessions = session_repository

    def register(self, username, password, role=ROLE_CLIENT):
        if not username or not password:
            return {"error": "champ_obligatoire"}
        if self.users.get_by_username(username):
            return {"error": "utilisateur_existant"}
        user = self.users.save(username, hash_password(password), role)
        return self._public(user)

    def login(self, username, password):
        user = self.users.get_by_username(username)
        if not user or not verify_password(password, user["password_hash"]):
            return {"error": "identifiants_invalides"}
        token = secrets.token_urlsafe(32)
        self.sessions.save(token, user["user_id"])
        return {"token": token, "user": self._public(user)}

    def get_user_by_token(self, token):
        if not token:
            return None
        user_id = self.sessions.get_user_id(token)
        if user_id is None:
            return None
        user = self.users.get(user_id)
        return self._public(user) if user else None

    def logout(self, token):
        if not self.sessions.delete(token):
            return {"error": "non_authentifie"}
        return {"logged_out": True}

    @staticmethod
    def _public(user):
        return {k: v for k, v in user.items() if k != "password_hash"}

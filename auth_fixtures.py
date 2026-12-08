"""Aide aux tests : service d'authentification et clients connectes."""
from auth.data_access import SessionRepository, UserRepository
from auth.service import AuthService


def make_auth_service():
    return AuthService(UserRepository(), SessionRepository())


def login_client(auth_service, username, password="mot-de-passe"):
    """Inscrit le client puis le connecte ; renvoie (jeton, user_id)."""
    auth_service.register(username, password)
    session = auth_service.login(username, password)
    return session["token"], session["user"]["user_id"]

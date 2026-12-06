ROLE_ADMIN = "administrateur"


class SeanceController:
    def __init__(self, service):
        self.service = service

    def handle_list_seances(self, film_id):
        return self.service.list_seances(film_id)

    def handle_get_places_disponibles(self, seance_id):
        return self.service.get_places_disponibles(seance_id)


class SeanceAdminController:
    """UC6 : acces reserve au role Administrateur."""

    def __init__(self, service):
        self.service = service

    @staticmethod
    def _check_role(role):
        if role is None:
            return {"error": "non_authentifie"}
        if role != ROLE_ADMIN:
            return {"error": "acces_refuse"}
        return None

    def handle_create_seance(self, role, film_id, date_heure, salle, capacite):
        denied = self._check_role(role)
        if denied:
            return denied
        return self.service.create_seance(film_id, date_heure, salle, capacite)

    def handle_update_seance(self, role, seance_id, date_heure=None, salle=None, capacite=None):
        denied = self._check_role(role)
        if denied:
            return denied
        return self.service.update_seance(seance_id, date_heure, salle, capacite)

    def handle_delete_seance(self, role, seance_id):
        denied = self._check_role(role)
        if denied:
            return denied
        return self.service.delete_seance(seance_id)

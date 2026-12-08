class ReservationController:
    """US-14 : toute action exige un jeton de session valide ; la reservation
    est faite au nom de l'utilisateur authentifie."""

    def __init__(self, service, auth_service):
        self.service = service
        self.auth_service = auth_service

    def _authenticate(self, token):
        return self.auth_service.get_user_by_token(token)

    def _owned_reservation(self, token, reservation_id):
        user = self._authenticate(token)
        if not user:
            return None, {"error": "non_authentifie"}
        reservation = self.service.get_reservation(reservation_id)
        if reservation and reservation["client_id"] != user["user_id"]:
            return None, {"error": "acces_refuse"}
        return user, None

    def handle_create_reservation(self, token, seance_id, place_number):
        user = self._authenticate(token)
        if not user:
            return {"error": "non_authentifie"}
        return self.service.create_reservation(user["user_id"], seance_id, place_number)

    def handle_confirm_reservation(self, token, reservation_id):
        _, denied = self._owned_reservation(token, reservation_id)
        if denied:
            return denied
        return self.service.confirm_reservation(reservation_id)

    def handle_cancel_reservation(self, token, reservation_id):
        _, denied = self._owned_reservation(token, reservation_id)
        if denied:
            return denied
        return self.service.cancel_reservation(reservation_id)

    def handle_get_my_reservations(self, token):
        user = self._authenticate(token)
        if not user:
            return {"error": "non_authentifie"}
        return self.service.get_reservations_by_client(user["user_id"])

class SeanceController:
    def __init__(self, service):
        self.service = service

    def handle_list_seances(self, film_id):
        return self.service.list_seances(film_id)

    def handle_get_places_disponibles(self, seance_id):
        return self.service.get_places_disponibles(seance_id)

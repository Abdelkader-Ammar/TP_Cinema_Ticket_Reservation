class SeanceService:
    def __init__(self, repository, film_repository=None, reservation_repository=None):
        self.repository = repository
        self.film_repository = film_repository
        self.reservation_repository = reservation_repository

    def list_seances(self, film_id):
        if self.film_repository is not None and not self.film_repository.get(film_id):
            return {"error": "film_introuvable"}
        return self.repository.get_by_film(film_id)

    def get_places_disponibles(self, seance_id):
        seance = self.repository.get(seance_id)
        if not seance:
            return {"error": "seance_introuvable"}
        places = [
            numero
            for numero in range(1, seance["capacite"] + 1)
            if not self.reservation_repository.place_is_taken(seance_id, numero)
        ]
        return {"seance_id": seance_id, "places": places}

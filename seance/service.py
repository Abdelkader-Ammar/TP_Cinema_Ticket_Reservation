class SeanceService:
    def __init__(self, repository, film_repository=None, reservation_repository=None):
        self.repository = repository
        self.film_repository = film_repository
        self.reservation_repository = reservation_repository

    # UC2 - consulter les seances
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

    # UC6 - gerer les seances
    def create_seance(self, film_id, date_heure, salle, capacite):
        if not film_id or not date_heure or not salle or not capacite:
            return {"error": "champ_obligatoire"}
        if self.film_repository is not None and not self.film_repository.get(film_id):
            return {"error": "film_introuvable"}
        if self.repository.salle_occupee(salle, date_heure):
            return {"error": "salle_occupee"}
        return self.repository.save(film_id, date_heure, salle, capacite)

    def update_seance(self, seance_id, date_heure=None, salle=None, capacite=None):
        seance = self.repository.get(seance_id)
        if not seance:
            return {"error": "seance_introuvable"}
        new_date = date_heure or seance["date_heure"]
        new_salle = salle or seance["salle"]
        new_capacite = capacite or seance["capacite"]
        if self.repository.salle_occupee(new_salle, new_date, exclude_id=seance_id):
            return {"error": "salle_occupee"}
        return self.repository.update(seance_id, new_date, new_salle, new_capacite)

    def delete_seance(self, seance_id):
        if not self.repository.get(seance_id):
            return {"error": "seance_introuvable"}
        if (
            self.reservation_repository is not None
            and self.reservation_repository.has_active_reservations(seance_id)
        ):
            return {"error": "seance_avec_reservations"}
        self.repository.delete(seance_id)
        return {"deleted": seance_id}

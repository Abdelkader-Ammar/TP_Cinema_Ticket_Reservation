class SeanceRepository:
    def __init__(self):
        self.seances = {}
        self.next_id = 1

    def save(self, film_id, date_heure, salle, capacite):
        seance_id = self.next_id
        self.next_id += 1
        self.seances[seance_id] = {
            "seance_id": seance_id,
            "film_id": film_id,
            "date_heure": date_heure,
            "salle": salle,
            "capacite": capacite,
        }
        return self.seances[seance_id]

    def get(self, seance_id):
        return self.seances.get(seance_id)

    def get_by_film(self, film_id):
        return sorted(
            (s for s in self.seances.values() if s["film_id"] == film_id),
            key=lambda s: s["date_heure"],
        )

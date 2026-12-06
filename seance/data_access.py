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

    def update(self, seance_id, date_heure, salle, capacite):
        seance = self.seances.get(seance_id)
        if not seance:
            return None
        seance["date_heure"] = date_heure
        seance["salle"] = salle
        seance["capacite"] = capacite
        return seance

    def delete(self, seance_id):
        if seance_id in self.seances:
            del self.seances[seance_id]
            return True
        return False

    def salle_occupee(self, salle, date_heure, exclude_id=None):
        return any(
            s["salle"] == salle
            and s["date_heure"] == date_heure
            and s["seance_id"] != exclude_id
            for s in self.seances.values()
        )

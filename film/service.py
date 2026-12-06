class FilmService:
    def __init__(self, repository):
        self.repository = repository

    def add_film(self, titre, duree, genre):
        if not titre or not duree or not genre:
            return {"error": "champ_obligatoire"}
        return self.repository.save(titre, duree, genre)

    def list_films(self):
        return self.repository.list_all()

    def get_film(self, film_id):
        film = self.repository.get(film_id)
        if not film:
            return {"error": "film_introuvable"}
        return film

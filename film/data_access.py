class FilmRepository:
    def __init__(self):
        self.films = {}
        self.next_id = 1

    def save(self, titre, duree, genre):
        film_id = self.next_id
        self.next_id += 1
        self.films[film_id] = {
            "film_id": film_id,
            "titre": titre,
            "duree": duree,
            "genre": genre,
        }
        return self.films[film_id]

    def get(self, film_id):
        return self.films.get(film_id)

    def list_all(self):
        return list(self.films.values())

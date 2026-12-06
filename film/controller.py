class FilmController:
    def __init__(self, service):
        self.service = service

    def handle_list_films(self):
        return self.service.list_films()

    def handle_get_film(self, film_id):
        return self.service.get_film(film_id)

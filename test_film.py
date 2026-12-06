import unittest
from film.controller import FilmController
from film.service import FilmService
from film.data_access import FilmRepository


class TestFilmUnit(unittest.TestCase):
    def setUp(self):
        self.repository = FilmRepository()
        self.service = FilmService(self.repository)
        self.controller = FilmController(self.service)

    def test_list_films_empty(self):
        self.assertEqual(self.controller.handle_list_films(), [])

    def test_list_films_returns_title_duration_genre(self):
        self.service.add_film("Film A", 120, "Drame")
        films = self.controller.handle_list_films()
        self.assertEqual(len(films), 1)
        self.assertEqual(films[0]["titre"], "Film A")
        self.assertEqual(films[0]["duree"], 120)
        self.assertEqual(films[0]["genre"], "Drame")

    def test_get_film_success(self):
        created = self.service.add_film("Film A", 120, "Drame")
        film = self.controller.handle_get_film(created["film_id"])
        self.assertEqual(film["titre"], "Film A")

    def test_get_film_not_found(self):
        self.assertEqual(self.controller.handle_get_film(999), {"error": "film_introuvable"})

    def test_add_film_missing_field(self):
        self.assertEqual(self.service.add_film("", 120, "Drame"), {"error": "champ_obligatoire"})
        self.assertEqual(self.controller.handle_list_films(), [])


class TestFilmIntegration(unittest.TestCase):
    def test_nominal_flow_list_then_details(self):
        repository = FilmRepository()
        service = FilmService(repository)
        controller = FilmController(service)
        service.add_film("Film A", 120, "Drame")
        service.add_film("Film B", 95, "Comedie")

        films = controller.handle_list_films()
        self.assertEqual([f["titre"] for f in films], ["Film A", "Film B"])

        details = controller.handle_get_film(films[1]["film_id"])
        self.assertEqual(details["duree"], 95)
        self.assertEqual(repository.get(films[1]["film_id"]), details)


if __name__ == "__main__":
    unittest.main()

import unittest
from auth_fixtures import login_client, make_auth_service
from film.data_access import FilmRepository
from reservation.controller import ReservationController
from reservation.data_access import ReservationRepository
from reservation.service import ReservationService
from seance.controller import SeanceController
from seance.data_access import SeanceRepository
from seance.service import SeanceService


class TestSeanceUnit(unittest.TestCase):
    def setUp(self):
        self.films = FilmRepository()
        self.reservations = ReservationRepository()
        self.repository = SeanceRepository()
        self.service = SeanceService(self.repository, self.films, self.reservations)
        self.controller = SeanceController(self.service)
        self.film = self.films.save("Film A", 120, "Drame")

    def test_list_seances_sorted_by_date(self):
        self.repository.save(self.film["film_id"], "2026-12-13T20:00", "Salle 2", 10)
        self.repository.save(self.film["film_id"], "2026-12-12T16:00", "Salle 1", 10)
        seances = self.controller.handle_list_seances(self.film["film_id"])
        self.assertEqual([s["date_heure"] for s in seances],
                         ["2026-12-12T16:00", "2026-12-13T20:00"])

    def test_list_seances_only_for_requested_film(self):
        other = self.films.save("Film B", 95, "Comedie")
        self.repository.save(self.film["film_id"], "2026-12-12T16:00", "Salle 1", 10)
        self.repository.save(other["film_id"], "2026-12-12T18:00", "Salle 2", 10)
        seances = self.controller.handle_list_seances(self.film["film_id"])
        self.assertEqual(len(seances), 1)

    def test_list_seances_film_without_seance(self):
        self.assertEqual(self.controller.handle_list_seances(self.film["film_id"]), [])

    def test_list_seances_unknown_film(self):
        self.assertEqual(self.controller.handle_list_seances(999), {"error": "film_introuvable"})

    def test_places_all_free(self):
        seance = self.repository.save(self.film["film_id"], "2026-12-12T16:00", "Salle 1", 4)
        result = self.controller.handle_get_places_disponibles(seance["seance_id"])
        self.assertEqual(result["places"], [1, 2, 3, 4])

    def test_places_exclude_pending_and_confirmed(self):
        seance = self.repository.save(self.film["film_id"], "2026-12-12T16:00", "Salle 1", 4)
        sid = seance["seance_id"]
        self.reservations.save(1, sid, 1, "pending")
        self.reservations.save(2, sid, 2, "confirmed")
        result = self.controller.handle_get_places_disponibles(sid)
        self.assertEqual(result["places"], [3, 4])

    def test_cancelled_place_is_available_again(self):
        seance = self.repository.save(self.film["film_id"], "2026-12-12T16:00", "Salle 1", 3)
        sid = seance["seance_id"]
        self.reservations.save(1, sid, 2, "cancelled")
        result = self.controller.handle_get_places_disponibles(sid)
        self.assertEqual(result["places"], [1, 2, 3])

    def test_places_unknown_seance(self):
        self.assertEqual(self.controller.handle_get_places_disponibles(999),
                         {"error": "seance_introuvable"})


class TestSeanceIntegration(unittest.TestCase):
    def test_nominal_flow_consult_then_reserve(self):
        films = FilmRepository()
        reservations = ReservationRepository()
        seances = SeanceRepository()
        consult = SeanceController(SeanceService(seances, films, reservations))
        auth = make_auth_service()
        reserve = ReservationController(ReservationService(reservations), auth)
        token, _ = login_client(auth, "client1")

        film = films.save("Film A", 120, "Drame")
        seances.save(film["film_id"], "2026-12-12T20:00", "Salle 2", 5)

        listed = consult.handle_list_seances(film["film_id"])
        seance_id = listed[0]["seance_id"]
        before = consult.handle_get_places_disponibles(seance_id)["places"]
        self.assertIn(3, before)

        reserve.handle_create_reservation(token, seance_id, 3)

        after = consult.handle_get_places_disponibles(seance_id)["places"]
        self.assertNotIn(3, after)
        self.assertEqual(len(after), len(before) - 1)


if __name__ == "__main__":
    unittest.main()

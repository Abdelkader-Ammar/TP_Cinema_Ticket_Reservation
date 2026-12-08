import unittest
from auth_fixtures import login_client, make_auth_service
from film.data_access import FilmRepository
from reservation.controller import ReservationController
from reservation.data_access import ReservationRepository
from reservation.service import ReservationService
from seance.controller import SeanceController
from seance.data_access import SeanceRepository
from seance.service import SeanceService


class TestCancelReservationUnit(unittest.TestCase):
    def setUp(self):
        self.repository = ReservationRepository()
        self.auth = make_auth_service()
        self.controller = ReservationController(ReservationService(self.repository), self.auth)
        self.token, _ = login_client(self.auth, "alice")

    def test_cancel_pending_reservation_frees_the_place(self):
        created = self.controller.handle_create_reservation(self.token, 101, 5)
        self.assertTrue(self.repository.place_is_taken(101, 5))
        self.controller.handle_cancel_reservation(self.token, created["reservation_id"])
        self.assertFalse(self.repository.place_is_taken(101, 5))

    def test_cancel_confirmed_reservation(self):
        created = self.controller.handle_create_reservation(self.token, 101, 5)
        self.controller.handle_confirm_reservation(self.token, created["reservation_id"])
        result = self.controller.handle_cancel_reservation(self.token, created["reservation_id"])
        self.assertEqual(result["status"], "cancelled")

    def test_cancelled_reservation_is_kept_with_its_history(self):
        created = self.controller.handle_create_reservation(self.token, 101, 5)
        self.controller.handle_cancel_reservation(self.token, created["reservation_id"])
        mine = self.controller.handle_get_my_reservations(self.token)
        self.assertEqual([r["status"] for r in mine], ["cancelled"])

    def test_cancel_unknown_reservation(self):
        self.assertEqual(self.controller.handle_cancel_reservation(self.token, 999),
                         {"error": "reservation_introuvable"})

    def test_cancel_twice_is_refused(self):
        created = self.controller.handle_create_reservation(self.token, 101, 5)
        self.controller.handle_cancel_reservation(self.token, created["reservation_id"])
        self.assertEqual(self.controller.handle_cancel_reservation(self.token, created["reservation_id"]),
                         {"error": "reservation_deja_annulee"})

    def test_cancelled_reservation_cannot_be_confirmed(self):
        created = self.controller.handle_create_reservation(self.token, 101, 5)
        self.controller.handle_cancel_reservation(self.token, created["reservation_id"])
        self.assertEqual(self.controller.handle_confirm_reservation(self.token, created["reservation_id"]),
                         {"error": "reservation_deja_traitee"})


class TestCancelReservationIntegration(unittest.TestCase):
    def test_nominal_flow_cancel_then_place_is_bookable_again(self):
        films = FilmRepository()
        reservations = ReservationRepository()
        seances = SeanceRepository()
        auth = make_auth_service()
        reserve = ReservationController(ReservationService(reservations), auth)
        client1, _ = login_client(auth, "client1")
        client2, client2_id = login_client(auth, "client2")
        consult = SeanceController(SeanceService(seances, films, reservations))

        film = films.save("Film A", 120, "Drame")
        seance = seances.save(film["film_id"], "2026-12-12T20:00", "Salle 2", 5)
        sid = seance["seance_id"]

        created = reserve.handle_create_reservation(client1, sid, 3)
        reserve.handle_confirm_reservation(client1, created["reservation_id"])
        self.assertNotIn(3, consult.handle_get_places_disponibles(sid)["places"])

        cancelled = reserve.handle_cancel_reservation(client1, created["reservation_id"])
        self.assertEqual(cancelled["status"], "cancelled")
        self.assertIn(3, consult.handle_get_places_disponibles(sid)["places"])

        rebooked = reserve.handle_create_reservation(client2, sid, 3)
        self.assertEqual(rebooked["status"], "pending")
        self.assertEqual(rebooked["client_id"], client2_id)


if __name__ == "__main__":
    unittest.main()

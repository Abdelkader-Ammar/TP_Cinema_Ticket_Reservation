import unittest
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
        self.controller = ReservationController(ReservationService(self.repository))

    def test_cancel_pending_reservation_frees_the_place(self):
        created = self.controller.handle_create_reservation(1, 101, 5)
        self.assertTrue(self.repository.place_is_taken(101, 5))
        self.controller.handle_cancel_reservation(created["reservation_id"])
        self.assertFalse(self.repository.place_is_taken(101, 5))

    def test_cancel_confirmed_reservation(self):
        created = self.controller.handle_create_reservation(1, 101, 5)
        self.controller.handle_confirm_reservation(created["reservation_id"])
        result = self.controller.handle_cancel_reservation(created["reservation_id"])
        self.assertEqual(result["status"], "cancelled")

    def test_cancelled_reservation_is_kept_with_its_history(self):
        created = self.controller.handle_create_reservation(1, 101, 5)
        self.controller.handle_cancel_reservation(created["reservation_id"])
        mine = self.controller.handle_get_my_reservations(1)
        self.assertEqual([r["status"] for r in mine], ["cancelled"])

    def test_cancel_unknown_reservation(self):
        self.assertEqual(self.controller.handle_cancel_reservation(999),
                         {"error": "reservation_introuvable"})

    def test_cancel_twice_is_refused(self):
        created = self.controller.handle_create_reservation(1, 101, 5)
        self.controller.handle_cancel_reservation(created["reservation_id"])
        self.assertEqual(self.controller.handle_cancel_reservation(created["reservation_id"]),
                         {"error": "reservation_deja_annulee"})

    def test_cancelled_reservation_cannot_be_confirmed(self):
        created = self.controller.handle_create_reservation(1, 101, 5)
        self.controller.handle_cancel_reservation(created["reservation_id"])
        self.assertEqual(self.controller.handle_confirm_reservation(created["reservation_id"]),
                         {"error": "reservation_deja_traitee"})


class TestCancelReservationIntegration(unittest.TestCase):
    def test_nominal_flow_cancel_then_place_is_bookable_again(self):
        films = FilmRepository()
        reservations = ReservationRepository()
        seances = SeanceRepository()
        reserve = ReservationController(ReservationService(reservations))
        consult = SeanceController(SeanceService(seances, films, reservations))

        film = films.save("Film A", 120, "Drame")
        seance = seances.save(film["film_id"], "2026-12-12T20:00", "Salle 2", 5)
        sid = seance["seance_id"]

        created = reserve.handle_create_reservation(1, sid, 3)
        reserve.handle_confirm_reservation(created["reservation_id"])
        self.assertNotIn(3, consult.handle_get_places_disponibles(sid)["places"])

        cancelled = reserve.handle_cancel_reservation(created["reservation_id"])
        self.assertEqual(cancelled["status"], "cancelled")
        self.assertIn(3, consult.handle_get_places_disponibles(sid)["places"])

        rebooked = reserve.handle_create_reservation(2, sid, 3)
        self.assertEqual(rebooked["status"], "pending")
        self.assertEqual(rebooked["client_id"], 2)


if __name__ == "__main__":
    unittest.main()

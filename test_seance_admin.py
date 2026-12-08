import unittest
from auth_fixtures import login_client, make_auth_service
from film.data_access import FilmRepository
from reservation.controller import ReservationController
from reservation.data_access import ReservationRepository
from reservation.service import ReservationService
from seance.controller import ROLE_ADMIN, SeanceAdminController, SeanceController
from seance.data_access import SeanceRepository
from seance.service import SeanceService


class TestSeanceAdminUnit(unittest.TestCase):
    def setUp(self):
        self.films = FilmRepository()
        self.reservations = ReservationRepository()
        self.seances = SeanceRepository()
        self.service = SeanceService(self.seances, self.films, self.reservations)
        self.admin = SeanceAdminController(self.service)
        self.film = self.films.save("Film A", 120, "Drame")
        self.fid = self.film["film_id"]

    def test_create_seance_success(self):
        result = self.admin.handle_create_seance(ROLE_ADMIN, self.fid, "2026-12-12T20:00", "Salle 2", 50)
        self.assertEqual(result["salle"], "Salle 2")
        self.assertEqual(len(self.seances.get_by_film(self.fid)), 1)

    def test_create_seance_missing_field(self):
        result = self.admin.handle_create_seance(ROLE_ADMIN, self.fid, "", "Salle 2", 50)
        self.assertEqual(result, {"error": "champ_obligatoire"})

    def test_create_seance_unknown_film(self):
        result = self.admin.handle_create_seance(ROLE_ADMIN, 999, "2026-12-12T20:00", "Salle 2", 50)
        self.assertEqual(result, {"error": "film_introuvable"})

    def test_create_seance_room_already_used(self):
        self.admin.handle_create_seance(ROLE_ADMIN, self.fid, "2026-12-12T20:00", "Salle 2", 50)
        result = self.admin.handle_create_seance(ROLE_ADMIN, self.fid, "2026-12-12T20:00", "Salle 2", 50)
        self.assertEqual(result, {"error": "salle_occupee"})

    def test_update_seance_success(self):
        created = self.admin.handle_create_seance(ROLE_ADMIN, self.fid, "2026-12-12T20:00", "Salle 2", 50)
        updated = self.admin.handle_update_seance(ROLE_ADMIN, created["seance_id"], date_heure="2026-12-13T18:00")
        self.assertEqual(updated["date_heure"], "2026-12-13T18:00")
        self.assertEqual(updated["salle"], "Salle 2")

    def test_update_seance_unknown(self):
        self.assertEqual(self.admin.handle_update_seance(ROLE_ADMIN, 999, salle="Salle 1"),
                         {"error": "seance_introuvable"})

    def test_update_seance_to_occupied_slot(self):
        self.admin.handle_create_seance(ROLE_ADMIN, self.fid, "2026-12-12T20:00", "Salle 2", 50)
        other = self.admin.handle_create_seance(ROLE_ADMIN, self.fid, "2026-12-12T22:00", "Salle 2", 50)
        result = self.admin.handle_update_seance(ROLE_ADMIN, other["seance_id"], date_heure="2026-12-12T20:00")
        self.assertEqual(result, {"error": "salle_occupee"})

    def test_delete_seance_success(self):
        created = self.admin.handle_create_seance(ROLE_ADMIN, self.fid, "2026-12-12T20:00", "Salle 2", 50)
        self.assertEqual(self.admin.handle_delete_seance(ROLE_ADMIN, created["seance_id"]),
                         {"deleted": created["seance_id"]})
        self.assertIsNone(self.seances.get(created["seance_id"]))

    def test_delete_seance_unknown(self):
        self.assertEqual(self.admin.handle_delete_seance(ROLE_ADMIN, 999), {"error": "seance_introuvable"})

    def test_delete_seance_with_active_reservation_refused(self):
        created = self.admin.handle_create_seance(ROLE_ADMIN, self.fid, "2026-12-12T20:00", "Salle 2", 50)
        self.reservations.save(1, created["seance_id"], 5, "confirmed")
        self.assertEqual(self.admin.handle_delete_seance(ROLE_ADMIN, created["seance_id"]),
                         {"error": "seance_avec_reservations"})

    def test_delete_seance_with_only_cancelled_reservation_allowed(self):
        created = self.admin.handle_create_seance(ROLE_ADMIN, self.fid, "2026-12-12T20:00", "Salle 2", 50)
        self.reservations.save(1, created["seance_id"], 5, "cancelled")
        self.assertEqual(self.admin.handle_delete_seance(ROLE_ADMIN, created["seance_id"]),
                         {"deleted": created["seance_id"]})

    def test_client_role_is_refused(self):
        result = self.admin.handle_create_seance("client", self.fid, "2026-12-12T20:00", "Salle 2", 50)
        self.assertEqual(result, {"error": "acces_refuse"})
        self.assertEqual(self.seances.get_by_film(self.fid), [])

    def test_no_role_is_refused(self):
        self.assertEqual(self.admin.handle_delete_seance(None, 1), {"error": "non_authentifie"})
        self.assertEqual(self.admin.handle_update_seance(None, 1, salle="Salle 1"), {"error": "non_authentifie"})


class TestSeanceAdminIntegration(unittest.TestCase):
    def test_nominal_flow_admin_creates_client_consults_and_reserves(self):
        films = FilmRepository()
        reservations = ReservationRepository()
        seances = SeanceRepository()
        service = SeanceService(seances, films, reservations)
        admin = SeanceAdminController(service)
        consult = SeanceController(service)
        auth = make_auth_service()
        reserve = ReservationController(ReservationService(reservations), auth)
        token, _ = login_client(auth, "client1")

        film = films.save("Film A", 120, "Drame")
        created = admin.handle_create_seance(ROLE_ADMIN, film["film_id"], "2026-12-12T20:00", "Salle 2", 10)

        listed = consult.handle_list_seances(film["film_id"])
        self.assertEqual([s["seance_id"] for s in listed], [created["seance_id"]])

        booking = reserve.handle_create_reservation(token, created["seance_id"], 4)
        self.assertEqual(admin.handle_delete_seance(ROLE_ADMIN, created["seance_id"]),
                         {"error": "seance_avec_reservations"})

        reserve.handle_cancel_reservation(token, booking["reservation_id"])
        self.assertEqual(admin.handle_delete_seance(ROLE_ADMIN, created["seance_id"]),
                         {"deleted": created["seance_id"]})
        self.assertEqual(consult.handle_list_seances(film["film_id"]), [])


if __name__ == "__main__":
    unittest.main()

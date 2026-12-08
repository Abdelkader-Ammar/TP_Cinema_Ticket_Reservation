import unittest
from auth_fixtures import login_client, make_auth_service
from payment.controller import PaymentController
from payment.data_access import PaymentRepository
from payment.service import PaymentService
from reservation.controller import ReservationController
from reservation.data_access import ReservationRepository
from reservation.service import ReservationService


class TestReserveThenPayThenConfirm(unittest.TestCase):
    """Scenario nominal complet de la fiche UC3 : reserver, payer (UC5), confirmer."""

    def setUp(self):
        self.reservation_repository = ReservationRepository()
        self.auth = make_auth_service()
        self.reservations = ReservationController(ReservationService(self.reservation_repository), self.auth)
        self.client1, _ = login_client(self.auth, "client1")
        self.client2, _ = login_client(self.auth, "client2")
        self.payments = PaymentController(PaymentService(PaymentRepository()))

    def test_nominal_flow_reserve_pay_confirm(self):
        created = self.reservations.handle_create_reservation(self.client1, 201, 12)
        self.assertEqual(created["status"], "pending")

        payment = self.payments.handle_payment("pay_%d" % created["reservation_id"], 12)
        self.assertEqual(payment["status"], "completed")

        confirmed = self.reservations.handle_confirm_reservation(self.client1, created["reservation_id"])
        self.assertEqual(confirmed["status"], "confirmed")
        self.assertTrue(self.reservation_repository.place_is_taken(201, 12))

    def test_alternative_place_taken_means_no_payment_needed(self):
        self.reservations.handle_create_reservation(self.client1, 201, 12)
        second = self.reservations.handle_create_reservation(self.client2, 201, 12)
        self.assertEqual(second, {"error": "place_deja_prise"})


if __name__ == "__main__":
    unittest.main()

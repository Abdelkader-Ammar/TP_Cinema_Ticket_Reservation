import unittest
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
        self.reservations = ReservationController(ReservationService(self.reservation_repository))
        self.payments = PaymentController(PaymentService(PaymentRepository()))

    def test_nominal_flow_reserve_pay_confirm(self):
        created = self.reservations.handle_create_reservation(42, 201, 12)
        self.assertEqual(created["status"], "pending")

        payment = self.payments.handle_payment("pay_%d" % created["reservation_id"], 12)
        self.assertEqual(payment["status"], "completed")

        confirmed = self.reservations.handle_confirm_reservation(created["reservation_id"])
        self.assertEqual(confirmed["status"], "confirmed")
        self.assertTrue(self.reservation_repository.place_is_taken(201, 12))

    def test_alternative_place_taken_means_no_payment_needed(self):
        self.reservations.handle_create_reservation(1, 201, 12)
        second = self.reservations.handle_create_reservation(2, 201, 12)
        self.assertEqual(second, {"error": "place_deja_prise"})


if __name__ == "__main__":
    unittest.main()

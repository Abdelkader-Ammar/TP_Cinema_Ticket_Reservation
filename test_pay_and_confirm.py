import unittest
from auth_fixtures import login_client, make_auth_service
from payment.controller import PaymentController
from payment.data_access import PaymentRepository
from payment.service import PaymentService
from reservation.controller import ReservationController
from reservation.data_access import ReservationRepository
from reservation.service import ReservationService


class TestPayAndConfirm(unittest.TestCase):
    """US-08 : la reservation est confirmee automatiquement apres un paiement accepte."""

    def setUp(self):
        self.reservation_repository = ReservationRepository()
        self.payment_repository = PaymentRepository()
        reservation_service = ReservationService(self.reservation_repository)
        self.auth = make_auth_service()
        self.reservations = ReservationController(reservation_service, self.auth)
        self.token, _ = login_client(self.auth, "client42")
        self.payments = PaymentController(PaymentService(self.payment_repository, reservation_service))

    def test_accepted_payment_confirms_reservation_in_one_operation(self):
        created = self.reservations.handle_create_reservation(self.token, 201, 12)

        result = self.payments.handle_pay_reservation(created["reservation_id"], 12)

        self.assertEqual(result["payment"]["status"], "completed")
        self.assertEqual(result["reservation"]["status"], "confirmed")
        self.assertEqual(self.reservation_repository.get(created["reservation_id"])["status"], "confirmed")

    def test_unknown_reservation_records_no_payment(self):
        result = self.payments.handle_pay_reservation(999, 12)

        self.assertEqual(result, {"error": "reservation_introuvable"})
        self.assertEqual(self.payment_repository.payments, {})

    def test_already_confirmed_reservation_is_not_paid_twice(self):
        created = self.reservations.handle_create_reservation(self.token, 201, 12)
        self.payments.handle_pay_reservation(created["reservation_id"], 12)

        second = self.payments.handle_pay_reservation(created["reservation_id"], 12)

        self.assertEqual(second, {"error": "reservation_deja_traitee"})
        self.assertEqual(len(self.payment_repository.payments), 1)

    def test_invalid_amount_leaves_reservation_pending(self):
        created = self.reservations.handle_create_reservation(self.token, 201, 12)

        result = self.payments.handle_pay_reservation(created["reservation_id"], 0)

        self.assertEqual(result, {"error": "montant_invalide"})
        self.assertEqual(self.reservation_repository.get(created["reservation_id"])["status"], "pending")
        self.assertEqual(self.payment_repository.payments, {})

    def test_cancelled_reservation_cannot_be_paid(self):
        created = self.reservations.handle_create_reservation(self.token, 201, 12)
        self.reservations.handle_cancel_reservation(self.token, created["reservation_id"])

        result = self.payments.handle_pay_reservation(created["reservation_id"], 12)

        self.assertEqual(result, {"error": "reservation_deja_traitee"})
        self.assertEqual(self.payment_repository.payments, {})


if __name__ == "__main__":
    unittest.main()

import unittest
from payment.controller import PaymentController
from payment.service import PaymentService
from payment.data_access import PaymentRepository


class TestPayment(unittest.TestCase):
    def test_process_payment(self):
        repository = PaymentRepository()
        service = PaymentService(repository)
        controller = PaymentController(service)

        result = controller.handle_payment("pay_1", 100)

        self.assertEqual(result["payment_id"], "pay_1")
        self.assertEqual(result["amount"], 100)
        self.assertEqual(result["status"], "completed")

    def test_invalid_amount_is_refused(self):
        repository = PaymentRepository()
        controller = PaymentController(PaymentService(repository))

        self.assertEqual(controller.handle_payment("pay_2", -5), {"error": "montant_invalide"})
        self.assertEqual(controller.handle_payment("pay_3", 0), {"error": "montant_invalide"})
        self.assertIsNone(repository.get("pay_2"))
        self.assertIsNone(repository.get("pay_3"))

    def test_same_payment_id_does_not_overwrite_first_payment(self):
        repository = PaymentRepository()
        controller = PaymentController(PaymentService(repository))

        controller.handle_payment("pay_4", 100)
        second = controller.handle_payment("pay_4", 50)

        self.assertEqual(second, {"error": "paiement_deja_traite"})
        self.assertEqual(repository.get("pay_4")["amount"], 100)


if __name__ == "__main__":
    unittest.main()

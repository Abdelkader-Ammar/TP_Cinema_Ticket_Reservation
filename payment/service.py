class PaymentService:
    def __init__(self, repository, reservation_service=None):
        self.repository = repository
        self.reservation_service = reservation_service

    def process_payment(self, payment_id, amount):
        if not isinstance(amount, (int, float)) or amount <= 0:
            return {"error": "montant_invalide"}
        if self.repository.get(payment_id):
            return {"error": "paiement_deja_traite"}
        self.repository.save(payment_id, amount, "completed")
        return self.repository.get(payment_id)

    def pay_reservation(self, reservation_id, amount):
        """US-08 : payer une reservation et la confirmer en une seule operation."""
        reservation = self.reservation_service.get_reservation(reservation_id)
        if not reservation:
            return {"error": "reservation_introuvable"}
        if reservation["status"] != "pending":
            return {"error": "reservation_deja_traitee"}

        payment = self.process_payment("pay_%d" % reservation_id, amount)
        if "error" in payment:
            return payment

        confirmed = self.reservation_service.confirm_reservation(reservation_id)
        return {"payment": payment, "reservation": confirmed}

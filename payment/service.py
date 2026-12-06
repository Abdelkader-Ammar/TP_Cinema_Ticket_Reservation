class PaymentService:
    def __init__(self, repository):
        self.repository = repository

    def process_payment(self, payment_id, amount):
        if not isinstance(amount, (int, float)) or amount <= 0:
            return {"error": "montant_invalide"}
        if self.repository.get(payment_id):
            return {"error": "paiement_deja_traite"}
        self.repository.save(payment_id, amount, "completed")
        return self.repository.get(payment_id)

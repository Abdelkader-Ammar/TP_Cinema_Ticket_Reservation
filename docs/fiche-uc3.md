# Fiche UC3 - Réserver une place

| Rubrique | Description |
|---|---|
| **Acteur principal** | Client |
| **Acteur secondaire** | Service de paiement (via UC5 Effectuer le paiement, relation « include ») |
| **Objectif** | Réserver une place pour une séance, puis confirmer la réservation après paiement |
| **Préconditions** | Le client est authentifié ; la séance existe |
| **Déclencheur** | Le client choisit une séance et un numéro de place |
| **Postconditions** | La réservation est à l'état `confirmed` ; la place n'est plus disponible pour les autres clients |

## Scénario nominal

1. Le client choisit une séance et un numéro de place.
2. Le système vérifie que la place n'est pas déjà prise pour cette séance (`place_is_taken`).
3. Le système crée la réservation avec le statut `pending`.
4. Le client effectue le paiement (UC5).
5. Le paiement est enregistré ; le système passe la réservation au statut `confirmed`.
6. Le système confirme la réservation au client.

## Scénarios alternatifs

| Étape | Cas | Résultat |
|---|---|---|
| 2a | Place déjà prise (réservation `pending` ou `confirmed` sur la même séance) | `{"error": "place_deja_prise"}`, aucune réservation créée |
| 5a | Réservation inexistante | `{"error": "reservation_introuvable"}` |
| 5b | Réservation déjà confirmée ou annulée | `{"error": "reservation_deja_traitee"}` |
| 4a | Paiement refusé ou service de paiement indisponible | La réservation reste `pending` (comportement cible, non encore implémenté) |

## Règle métier

Une place est indisponible tant qu'une réservation `pending` ou `confirmed` existe pour la même séance et le même numéro. Une réservation `cancelled` libère la place (UC4).

## Exigences techniques liées

- Authentification requise avant toute réservation.
- Paiement traité en moins de 3 secondes (UC5).

## Traçabilité

| Élément | Référence |
|---|---|
| Ticket | Issue #3 |
| Branche | `feature/UC3-reserver-place` (fusionnée dans `main`, commit `7023e35`) |
| Code | `reservation/controller.py`, `reservation/service.py`, `reservation/data_access.py` |
| Tests unitaires | `test_reservation.py` : `TestReservationUnit` (8 tests) |
| Test d'intégration | `test_reservation.py` : `TestReservationIntegration` (scénario nominal réserver puis confirmer) |
| Test d'intégration du scénario nominal complet | `test_reservation_payment.py` : réserver, payer (UC5), confirmer |
| Diagrammes | `docs/classes.puml`, `docs/sequence.puml` |

## Écart connu

L'enchaînement paiement puis confirmation n'est pas encore une opération unique dans le code : `handle_payment` (UC5) et `handle_confirm_reservation` (UC3) sont appelés l'un après l'autre. Le test `test_reservation_payment.py` vérifie cet enchaînement.

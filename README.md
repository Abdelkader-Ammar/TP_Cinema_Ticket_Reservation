# TP_Cinema_Ticket_Reservation

## Description
Système de réservation de cinéma permettant aux clients de consulter les films et séances, réserver ou annuler une place, et effectuer le paiement en ligne. Les administrateurs peuvent gérer les séances.

## Classe
RT4

## Membres du groupe
- Abdelkader Ammar
- Salah Chafai
- Adem Kefi
- Med Hadi Graba

## Cas d'utilisation

| UC | Cas d'utilisation | Ticket | Branche | Code | Tests |
|---|---|---|---|---|---|
| UC1 | Consulter les films | #1 | `feature/UC1-consulter-films` | `film/` | `test_film.py` |
| UC2 | Consulter les séances | #2 | `feature/UC2-consulter-seances` | `seance/` | `test_seance.py` |
| UC3 | Réserver une place | #3 | `feature/UC3-reserver-place` | `reservation/` | `test_reservation.py`, `test_reservation_payment.py` |
| UC4 | Annuler une réservation | #4 | `feature/UC4-annuler-reservation` | `reservation/` | `test_cancel_reservation.py` |
| UC5 | Effectuer le paiement (UC à risque) | #5 | `feature/UC5-paiement` | `payment/` | `test_payment.py` |
| UC6 | Gérer les séances | #6 | `feature/UC6-gerer-seances` | `seance/` | `test_seance_admin.py` |
| US-14 | S'authentifier avant de réserver (transverse) | US-14 | `feature/US-14-authentification` | `auth/` | `test_auth.py` |

Chaque UC est implémenté en trois couches : `controller.py` (point d'entrée), `service.py` (logique métier), `data_access.py` (accès aux données).

## Lancer les tests

```
python -m unittest discover -v
```

Les mêmes tests sont exécutés par GitHub Actions à chaque push (`.github/workflows/ci.yml`).

## Documentation (`docs/`)

| Fichier | Contenu |
|---|---|
| `inception.md` | Vision, acteurs, UC, priorisation, plan des itérations |
| `use-case.puml` | Diagramme de cas d'utilisation |
| `fiche-uc3.md` | Fiche du UC3 Réserver une place |
| `classes.puml`, `sequence.puml` | Diagrammes de classes et de séquence |
| `exigences.md` | Exigences fonctionnelles et techniques |
| `vmodele.puml` | Cycle en Y 2TUP et point de fusion |
| `reponses_techniques.md` | Réponses aux questions techniques |

## Jalons (tags)

| Tag | Phase | Contenu |
|---|---|---|
| `v0.1-elaboration` | Élaboration | Architecture de base du UC5 et premier test en CI |
| `v0.2-construction` | Construction | Les six UC implémentés en couches, avec tests |

La phase de transition (revue croisée par une autre équipe, livraison) n'a pas encore de tag.

## Conventions
- Une branche `feature/UCx-...` par cas d'utilisation, fusionnée dans `main` avec `--no-ff`.
- Le message de fusion contient `Closes #n` pour fermer le ticket du UC.
- Les jalons de phase sont des tags Git.

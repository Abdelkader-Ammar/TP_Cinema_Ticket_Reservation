import unittest
from auth.controller import AuthController
from auth.data_access import SessionRepository, UserRepository
from auth.password import hash_password, verify_password
from auth.service import AuthService
from reservation.controller import ReservationController
from reservation.data_access import ReservationRepository
from reservation.service import ReservationService


class TestPasswordHashing(unittest.TestCase):
    def test_password_is_never_stored_in_clear(self):
        users = UserRepository()
        AuthService(users, SessionRepository()).register("alice", "s3cret!")
        stored = users.get_by_username("alice")
        self.assertNotEqual(stored["password_hash"], "s3cret!")
        self.assertNotIn("s3cret!", stored["password_hash"])

    def test_same_password_gives_different_hashes(self):
        self.assertNotEqual(hash_password("s3cret!"), hash_password("s3cret!"))

    def test_verify_password(self):
        stored = hash_password("s3cret!")
        self.assertTrue(verify_password("s3cret!", stored))
        self.assertFalse(verify_password("wrong", stored))
        self.assertFalse(verify_password("s3cret!", "not-a-hash"))

    def test_hash_is_not_exposed_by_the_service(self):
        service = AuthService(UserRepository(), SessionRepository())
        user = service.register("alice", "s3cret!")
        self.assertNotIn("password_hash", user)
        self.assertNotIn("password_hash", service.login("alice", "s3cret!")["user"])


class TestAuthService(unittest.TestCase):
    def setUp(self):
        self.controller = AuthController(AuthService(UserRepository(), SessionRepository()))
        self.controller.handle_register("alice", "s3cret!")

    def test_valid_credentials_deliver_a_session_token(self):
        session = self.controller.handle_login("alice", "s3cret!")
        self.assertTrue(session["token"])
        self.assertEqual(session["user"]["username"], "alice")
        self.assertEqual(self.controller.service.get_user_by_token(session["token"])["username"], "alice")

    def test_each_login_delivers_a_new_token(self):
        first = self.controller.handle_login("alice", "s3cret!")["token"]
        second = self.controller.handle_login("alice", "s3cret!")["token"]
        self.assertNotEqual(first, second)

    def test_wrong_password_is_refused(self):
        self.assertEqual(self.controller.handle_login("alice", "wrong"),
                         {"error": "identifiants_invalides"})

    def test_unknown_user_is_refused(self):
        self.assertEqual(self.controller.handle_login("bob", "s3cret!"),
                         {"error": "identifiants_invalides"})

    def test_register_existing_user_is_refused(self):
        self.assertEqual(self.controller.handle_register("alice", "other"),
                         {"error": "utilisateur_existant"})

    def test_register_missing_field_is_refused(self):
        self.assertEqual(self.controller.handle_register("", "pw"), {"error": "champ_obligatoire"})
        self.assertEqual(self.controller.handle_register("bob", ""), {"error": "champ_obligatoire"})

    def test_logout_invalidates_the_token(self):
        token = self.controller.handle_login("alice", "s3cret!")["token"]
        self.assertEqual(self.controller.handle_logout(token), {"logged_out": True})
        self.assertIsNone(self.controller.service.get_user_by_token(token))
        self.assertEqual(self.controller.handle_logout(token), {"error": "non_authentifie"})


class TestReservationRequiresAuthentication(unittest.TestCase):
    """US-14 : sans jeton, jeton valide, mot de passe errone."""

    def setUp(self):
        self.repository = ReservationRepository()
        self.auth = AuthService(UserRepository(), SessionRepository())
        self.reservations = ReservationController(ReservationService(self.repository), self.auth)
        self.alice_id = self.auth.register("alice", "s3cret!")["user_id"]
        self.alice = self.auth.login("alice", "s3cret!")["token"]

    def test_reservation_without_token_is_refused(self):
        self.assertEqual(self.reservations.handle_create_reservation(None, 101, 5),
                         {"error": "non_authentifie"})
        self.assertFalse(self.repository.place_is_taken(101, 5))

    def test_reservation_with_unknown_token_is_refused(self):
        self.assertEqual(self.reservations.handle_create_reservation("forged-token", 101, 5),
                         {"error": "non_authentifie"})
        self.assertEqual(self.repository.reservations, {})

    def test_reservation_with_valid_token_is_made_in_the_user_name(self):
        result = self.reservations.handle_create_reservation(self.alice, 101, 5)
        self.assertEqual(result["status"], "pending")
        self.assertEqual(result["client_id"], self.alice_id)

    def test_wrong_password_gives_no_token_and_no_reservation(self):
        session = self.auth.login("alice", "wrong")
        self.assertEqual(session, {"error": "identifiants_invalides"})
        self.assertEqual(self.reservations.handle_create_reservation(session.get("token"), 101, 5),
                         {"error": "non_authentifie"})
        self.assertEqual(self.repository.reservations, {})

    def test_token_is_refused_after_logout(self):
        self.auth.logout(self.alice)
        self.assertEqual(self.reservations.handle_create_reservation(self.alice, 101, 5),
                         {"error": "non_authentifie"})

    def test_other_actions_require_a_token(self):
        created = self.reservations.handle_create_reservation(self.alice, 101, 5)
        rid = created["reservation_id"]
        self.assertEqual(self.reservations.handle_confirm_reservation(None, rid), {"error": "non_authentifie"})
        self.assertEqual(self.reservations.handle_cancel_reservation(None, rid), {"error": "non_authentifie"})
        self.assertEqual(self.reservations.handle_get_my_reservations(None), {"error": "non_authentifie"})
        self.assertEqual(self.repository.get(rid)["status"], "pending")

    def test_client_cannot_touch_another_client_reservation(self):
        created = self.reservations.handle_create_reservation(self.alice, 101, 5)
        self.auth.register("bob", "pw-bob")
        bob = self.auth.login("bob", "pw-bob")["token"]
        rid = created["reservation_id"]
        self.assertEqual(self.reservations.handle_cancel_reservation(bob, rid), {"error": "acces_refuse"})
        self.assertEqual(self.reservations.handle_confirm_reservation(bob, rid), {"error": "acces_refuse"})
        self.assertEqual(self.reservations.handle_get_my_reservations(bob), [])
        self.assertEqual(self.repository.get(rid)["status"], "pending")


class TestAuthIntegration(unittest.TestCase):
    def test_nominal_flow_register_login_reserve_logout(self):
        auth_service = AuthService(UserRepository(), SessionRepository())
        auth = AuthController(auth_service)
        reservations = ReservationController(ReservationService(ReservationRepository()), auth_service)

        user = auth.handle_register("alice", "s3cret!")
        token = auth.handle_login("alice", "s3cret!")["token"]

        created = reservations.handle_create_reservation(token, 201, 12)
        self.assertEqual(created["client_id"], user["user_id"])
        self.assertEqual([r["reservation_id"] for r in reservations.handle_get_my_reservations(token)],
                         [created["reservation_id"]])

        auth.handle_logout(token)
        self.assertEqual(reservations.handle_create_reservation(token, 201, 13),
                         {"error": "non_authentifie"})


if __name__ == "__main__":
    unittest.main()

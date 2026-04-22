from django.test import TestCase
from .models import Session, Participant, Allocation
from .engine import AllocationEngine


class AllocationEngineTests(TestCase):
    """
    Tests for all three hard constraints
    plus the happy path.
    Each test is independent — setUp creates fresh data.
    """

    def setUp(self):
        self.engine = AllocationEngine()
        self.session = Session.objects.create(
            name="Python Basics",
            capacity=5,
            department_limit=2
        )
        self.participant = Participant.objects.create(
            name="Thembiso",
            department="Engineering",
            email="thembiso@test.com"
        )

    def test_successful_allocation(self):
        """Happy path — valid participant and available session."""
        result = self.engine.allocate(self.participant, self.session)
        self.assertTrue(result["success"])
        self.assertEqual(result["code"], "ALLOCATION_SUCCESS")

    def test_overbooking_prevented(self):
        """Hard constraint 1 — full session must reject new allocations."""
        self.session.capacity = 1
        self.session.save()

        p2 = Participant.objects.create(
            name="Alice",
            department="Finance",
            email="alice@test.com"
        )

        # Fill the session
        Allocation.objects.create(
            participant=self.participant,
            session=self.session
        )

        result = self.engine.allocate(p2, self.session)
        self.assertFalse(result["success"])
        self.assertEqual(result["code"], "SESSION_FULL")

    def test_duplicate_allocation_prevented(self):
        """Hard constraint 2 — same participant cannot book same session twice."""
        Allocation.objects.create(
            participant=self.participant,
            session=self.session
        )

        result = self.engine.allocate(self.participant, self.session)
        self.assertFalse(result["success"])
        self.assertEqual(result["code"], "DUPLICATE_ALLOCATION")

    def test_department_limit_enforced(self):
        """Hard constraint 3 — department cannot exceed its cap per session."""
        self.session.department_limit = 1
        self.session.save()

        p2 = Participant.objects.create(
            name="Bob",
            department="Engineering",
            email="bob@test.com"
        )

        # First Engineering person fills the dept limit
        Allocation.objects.create(
            participant=self.participant,
            session=self.session
        )

        result = self.engine.allocate(p2, self.session)
        self.assertFalse(result["success"])
        self.assertEqual(result["code"], "DEPARTMENT_LIMIT_EXCEEDED")
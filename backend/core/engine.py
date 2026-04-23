class AllocationEngine:
    """
    Core business logic for seat allocation.

    Design principles applied:
    - Single Responsibility: only handles allocation logic
    - Fail Fast: cheapest checks run first
    - Defensive Programming: every failure returns a reason
    - Open/Closed: new constraints can be added without
      changing existing ones
    """

    def allocate(self, participant, session):
        """
        Attempts to allocate a participant to a session.

        Checks three hard constraints in order:
        1. Session capacity
        2. Duplicate allocation
        3. Department limit

        Returns:
            dict with keys: success (bool), reason (str), code (str)
        """

        # Hard Constraint 1: Capacity
        # Cheapest check — just a count comparison
        if session.is_full():
            return {
                "success": False,
                "reason": "Session is fully booked",
                "code": "SESSION_FULL"
            }

        # Hard Constraint 2: Duplicate allocation
        # Check if this exact pair already exists as active
        already_allocated = session.allocations.filter(
            participant=participant,
            status='active'
        ).exists()

        if already_allocated:
            return {
                "success": False,
                "reason": "Participant already allocated to this session",
                "code": "DUPLICATE_ALLOCATION"
            }

        # Hard Constraint 3: Department limit
        # Count how many from this department are already in
        dept_count = session.department_count(participant.department)
        if dept_count >= session.department_limit:
            return {
                "success": False,
                "reason": f"Department limit reached for {participant.department}",
                "code": "DEPARTMENT_LIMIT_EXCEEDED"
            }

        # All constraints passed — approve allocation
        return {
            "success": True,
            "reason": "Allocated successfully",
            "code": "ALLOCATION_SUCCESS"
        }

    def cancel_allocation(self, participant, session):
        """
        Cancels an active allocation.

        Does not delete the record — marks as cancelled.
        This preserves the audit trail for reporting.

        Returns:
            dict with keys: success (bool), reason (str), code (str)
        """
        allocation = session.allocations.filter(
            participant=participant,
            status='active'
        ).first()

        if not allocation:
            return {
                "success": False,
                "reason": "No active allocation found",
                "code": "NOT_FOUND"
            }

        allocation.status = 'cancelled'
        allocation.save()

        return {
            "success": True,
            "reason": "Allocation cancelled successfully",
            "code": "CANCELLED"
        }
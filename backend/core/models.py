from django.db import models


class Session(models.Model):
    """
    Represents a training session.
    Has a capacity limit and a per-department limit.
    Knows how to check itself — encapsulation principle.
    """
    name = models.CharField(max_length=255)
    capacity = models.IntegerField()
    department_limit = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    def is_full(self):
        """
        Returns True if active allocations have reached capacity.
        Encapsulated here so logic lives in one place.
        """
        return self.allocations.filter(
            status='active'
        ).count() >= self.capacity

    def department_count(self, department):
        """
        Returns how many active allocations exist
        for a given department in this session.
        """
        return self.allocations.filter(
            participant__department=department,
            status='active'
        ).count()

    def __str__(self):
        return self.name

    class Meta:
        db_table = 'sessions'


class Participant(models.Model):
    """
    Represents an employee to be allocated
    to a training session.
    """
    name = models.CharField(max_length=255)
    department = models.CharField(max_length=255)
    email = models.EmailField(unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} ({self.department})"

    class Meta:
        db_table = 'participants'


class Allocation(models.Model):
    """
    Records the relationship between a Participant and a Session.
    Uses status field instead of deletion — preserves audit trail.
    unique_together enforces no duplicates at the database level.
    """
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('cancelled', 'Cancelled'),
    ]

    participant = models.ForeignKey(
        Participant,
        on_delete=models.CASCADE,
        related_name='allocations'
    )
    session = models.ForeignKey(
        Session,
        on_delete=models.CASCADE,
        related_name='allocations'
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='active'
    )
    allocated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'allocations'
        unique_together = ['participant', 'session']

    def __str__(self):
        return f"{self.participant.name} → {self.session.name}"
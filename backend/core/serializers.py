from rest_framework import serializers
from .models import Session, Participant, Allocation


class ParticipantSerializer(serializers.ModelSerializer):
    class Meta:
        model = Participant
        fields = ['id', 'name', 'department', 'email']


class AllocationSerializer(serializers.ModelSerializer):
    participant = ParticipantSerializer(read_only=True)
    session_name = serializers.CharField(
        source='session.name',
        read_only=True
    )

    class Meta:
        model = Allocation
        fields = [
            'id', 'participant', 'session_name',
            'status', 'allocated_at'
        ]


class SessionSerializer(serializers.ModelSerializer):
    allocations = AllocationSerializer(many=True, read_only=True)
    is_full = serializers.SerializerMethodField()
    spots_remaining = serializers.SerializerMethodField()
    active_count = serializers.SerializerMethodField()

    def get_is_full(self, obj):
        return obj.is_full()

    def get_spots_remaining(self, obj):
        active = obj.allocations.filter(status='active').count()
        return obj.capacity - active

    def get_active_count(self, obj):
        return obj.allocations.filter(status='active').count()

    class Meta:
        model = Session
        fields = [
            'id', 'name', 'capacity', 'department_limit',
            'is_full', 'spots_remaining', 'active_count',
            'allocations'
        ]

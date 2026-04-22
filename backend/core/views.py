from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Session, Participant, Allocation
from .serializers import (
    SessionSerializer,
    ParticipantSerializer,
    AllocationSerializer
)
from .engine import AllocationEngine

engine = AllocationEngine()


class SessionListView(APIView):
    """
    GET /api/sessions/
    Returns all sessions with live capacity status.
    """
    def get(self, request):
        sessions = Session.objects.all()
        serializer = SessionSerializer(sessions, many=True)
        return Response(serializer.data)


class ParticipantListView(APIView):
    """
    GET /api/participants/
    Returns all participants.
    """
    def get(self, request):
        participants = Participant.objects.all()
        serializer = ParticipantSerializer(participants, many=True)
        return Response(serializer.data)


class AllocationListView(APIView):
    """
    GET /api/allocations/
    Returns all active allocations.
    """
    def get(self, request):
        allocations = Allocation.objects.filter(
            status='active'
        ).select_related('participant', 'session')
        serializer = AllocationSerializer(allocations, many=True)
        return Response(serializer.data)


class AllocateView(APIView):
    """
    POST /api/allocate/
    Body: { "participant_id": 1, "session_id": 1 }

    Runs allocation engine.
    Persists to database only if all constraints pass.
    """
    def post(self, request):
        participant_id = request.data.get('participant_id')
        session_id = request.data.get('session_id')

        # Input validation
        if not participant_id or not session_id:
            return Response(
                {
                    "success": False,
                    "reason": "participant_id and session_id are required"
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        # Fetch participant
        try:
            participant = Participant.objects.get(id=participant_id)
        except Participant.DoesNotExist:
            return Response(
                {"success": False, "reason": "Participant not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        # Fetch session
        try:
            session = Session.objects.get(id=session_id)
        except Session.DoesNotExist:
            return Response(
                {"success": False, "reason": "Session not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        # Run engine — check all constraints
        result = engine.allocate(participant, session)

        # Reject if any constraint failed
        if not result["success"]:
            return Response(result, status=status.HTTP_400_BAD_REQUEST)

        # All constraints passed — persist to database
        allocation = Allocation.objects.create(
            participant=participant,
            session=session
        )

        return Response(
            {
                "success": True,
                "reason": result["reason"],
                "allocation_id": allocation.id,
                "participant": participant.name,
                "session": session.name
            },
            status=status.HTTP_201_CREATED
        )


class CancelView(APIView):
    """
    POST /api/cancel/
    Body: { "participant_id": 1, "session_id": 1 }

    Cancels an active allocation.
    Record is kept for audit trail — status set to cancelled.
    """
    def post(self, request):
        participant_id = request.data.get('participant_id')
        session_id = request.data.get('session_id')

        try:
            participant = Participant.objects.get(id=participant_id)
            session = Session.objects.get(id=session_id)
        except (Participant.DoesNotExist, Session.DoesNotExist):
            return Response(
                {"success": False, "reason": "Participant or session not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        result = engine.cancel_allocation(participant, session)

        if not result["success"]:
            return Response(result, status=status.HTTP_400_BAD_REQUEST)

        return Response(result)
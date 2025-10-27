from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Calendar, Event
from .serializers import CalendarSerializer, EventSerializer
from core.permissions import IsAdminUserRole 

 # custom permission to allow only admin users

class AdminCalendarViewSet(viewsets.ModelViewSet):
    queryset = Calendar.objects.all()
    serializer_class = CalendarSerializer
    permission_classes = [IsAdminUserRole]

    @action(detail=True, methods=["post"])
    def approve(self, request, pk=None):
        calendar = self.get_object()
        calendar.is_approved = True
        calendar.save()
        return Response({"message": f"Calendar '{calendar.name}' approved"})

    @action(detail=True, methods=["post"])
    def delete_calendar(self, request, pk=None):
        calendar = self.get_object()
        calendar.delete()
        return Response({"message": "Calendar deleted"})


class AdminEventViewSet(viewsets.ModelViewSet):
    queryset = Event.objects.all()
    serializer_class = EventSerializer
    permission_classes = [IsAdminUserRole]

    @action(detail=True, methods=["post"])
    def approve(self, request, pk=None):
        event = self.get_object()
        event.is_approved = True
        event.save()
        return Response({"message": f"Event '{event.title}' approved"})

    @action(detail=True, methods=["post"])
    def delete_event(self, request, pk=None):
        event = self.get_object()
        event.delete()
        return Response({"message": "Event deleted"})

from django.shortcuts import render
from rest_framework import viewsets, status, generics, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.contrib.auth import get_user_model
from .models import LessonRequest
from .serializers import LessonRequestSerializer, LessonRequestCreateSerializer, LessonRequestStatusUpdateSerializer
from .permissions import IsParticipant
from drf_spectacular.utils import extend_schema

User = get_user_model()

class LessonRequestViewSet(viewsets.ModelViewSet):
    queryset = LessonRequest.objects.all().select_related("student", "tutor", "subject")
    permission_classes = [IsAuthenticated, IsParticipant]

    def get_serializer_class(self):
        if self.action in ["create"]:
            return LessonRequestCreateSerializer
        return LessonRequestSerializer
    
    def get_queryset(self):
        user = self.request.user
        qs = super().get_queryset()
        if user.is_staff:
            return qs
        if getattr(user, "role", None) == "tutor":
            return qs.filter(tutor=user)
        return qs.filter(student=user)
    
    def perform_create(self, serializer):
        if getattr(self.request.user, "role", None) != "student" and not self.request.user.is_staff:
            return Response({"detay":"Sadece öğrenciler ders talebi oluşturabilir"}, status=status.HTTP_403_FORBIDDEN)
        serializer.save()

    @extend_schema(responses=LessonRequestSerializer)
    @action(detail=True, methods=["post"])
    def approved(self, request, pk=None):
        lesson_request = self.get_object()
        if request.user.id != lesson_request.tutor_id and not request.user.is_staff:
            return Response({"detay":"Sadece ilgili eğitmen onaylayabilir."}, status=403)
        if lesson_request.status != LessonRequest.PENDING:
            return Response({"detay":"Sadece bekleyen talepler onaylayabilir."}, status=400)
        lesson_request.status = LessonRequest.APPROVED
        lesson_request.save(update_fields=["status", "updated_at"])
        return Response(LessonRequestSerializer(lesson_request).data)
    
    @extend_schema(responses=LessonRequestSerializer)
    @action(detail=True, methods=["post"])
    def rejected(self, request, pk=None):
        lesson_request = self.get_object()
        if request.user.id != lesson_request.student_id and not request.user.is_staff:
            return Response({"detail": "Sadece talebi açan öğrenci reddedebilir."}, status=403)
        if lesson_request.status not in [LessonRequest.PENDING, LessonRequest.ACCEPTED]:
            return Response({"detail": "Sadece bekleyen veya kabul edilmiş talepler reddedilebilir."}, status=400)
        lesson_request.status = LessonRequest.REJECTED
        lesson_request.save(update_fields=["status", "updated_at"])
        return Response(LessonRequestSerializer(lesson_request).data)
    
class LessonRequestStatusUpdateView(generics.UpdateAPIView):
    querset = LessonRequest.objects.all()
    serializer_class = LessonRequestStatusUpdateSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        # sadece kendi tutor isteklerini görebilmesi için
        return LessonRequest.objects.filter(tutor=self.request.user)
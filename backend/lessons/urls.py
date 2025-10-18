from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import LessonRequestViewSet, LessonRequestStatusUpdateView

router = DefaultRouter()
router.register("lesson-requests", LessonRequestViewSet, basename="lesson-request")

urlpatterns = [
    path("", include(router.urls)),
    path("lesson-requests/<int:pk>/status/", LessonRequestStatusUpdateView.as_view(), name= "lessonrequest-status"),
]
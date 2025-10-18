from django.urls import path
from .views import SubjectListView, TutorListView, TutorDetailView, subject_detail

app_name = 'catalog'

urlpatterns = [
    path("subjects/", SubjectListView.as_view(), name="subject-list"),
    path("tutors/", TutorListView.as_view(), name="tutor-list"),
    path("tutor/<int:pk>", TutorDetailView.as_view(), name="tutor-detail"),
    path("subjects/<int:pk>/", subject_detail, name="subject-detail"),
]

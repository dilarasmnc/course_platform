from django.shortcuts import get_object_or_404, render
from django.contrib.auth import get_user_model
from rest_framework import generics
from rest_framework.permissions import AllowAny
from django_filters import rest_framework as filters

from .models import Subject
from .serializers import SubjectSerializer, TutorSerializer

User = get_user_model()

# ---------- SUBJECT LIST API ----------
class SubjectListView(generics.ListAPIView):
    queryset = Subject.objects.all().order_by("name")
    permission_classes = [AllowAny]
    serializer_class = SubjectSerializer
    filter_backends = [filters.DjangoFilterBackend]


# ---------- TUTOR FILTER ----------
class TutorFilter(filters.FilterSet):
    subject = filters.NumberFilter(field_name="tutorprofile__subjects", lookup_expr="exact")
    min_rate = filters.NumberFilter(field_name="tutorprofile__hourly_rate", lookup_expr="gte")
    max_rate = filters.NumberFilter(field_name="tutorprofile__hourly_rate", lookup_expr="lte")

    class Meta:
        model = User
        fields = ["subject", "min_rate", "max_rate"]


# ---------- TUTOR LIST API ----------
class TutorListView(generics.ListAPIView):
    permission_classes = [AllowAny]
    serializer_class = TutorSerializer
    filter_backends = [filters.DjangoFilterBackend]
    filterset_class = TutorFilter
    search_fields = ["username", "tutorprofile__bio"]
    ordering_fields = ["tutorprofile__rating", "tutorprofile__hourly_rate", "username"]
    ordering = ["-tutorprofile__rating"]

    def get_queryset(self):
        return (
            User.objects.filter(role=getattr(User, "TUTOR", "tutor"))
            .select_related("tutorprofile")
            .prefetch_related("tutorprofile__subjects")
        )


# ---------- TUTOR DETAIL API ----------
class TutorDetailView(generics.RetrieveAPIView):
    permission_classes = [AllowAny]
    serializer_class = TutorSerializer

    def get_queryset(self):
        return (
            User.objects.filter(role=getattr(User, "TUTOR", "tutor"))
            .select_related("tutorprofile")
            .prefetch_related("tutorprofile__subjects")
        )


# ---------- SUBJECT DETAIL (Web Sayfası) ----------
def subject_detail(request, pk):
    """
    Web tarafında 'Eğitime Git' butonu tıklanınca açılan sayfa.
    İlgili Subject verisini HTML sayfasına aktarır.
    """
    subject = get_object_or_404(Subject, pk=pk)
    # (ileride bu derse ait eğitmenleri de buradan gönderebiliriz)
    return render(request, "catalog/subject_detail.html", {"subject": subject})

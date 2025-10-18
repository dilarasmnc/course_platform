from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import Subject

User = get_user_model()

class SubjectSerializer(serializers.ModelSerializer):
    class Meta:
        model = Subject
        fields = ("id", "name")

class TutorSerializer(serializers.ModelSerializer):
    bio = serializers.CharField(source="tutorprofile.bio", read_only=True)
    hourly_rate = serializers.DecimalField(source="tutorprofile.hourly_rate", max_digits=6, decimal_places=2, read_only=True)
    rating = serializers.FloatField(source="tutorprofile.rating", read_only=True)
    subjects = SubjectSerializer(source="tutorprofile.subjects", many=True, read_only=True)

    class Meta:
        model = User
        fields = ("id", "username", "first_name", "last_name", "bio", "hourly_rate", "rating", "subjects")
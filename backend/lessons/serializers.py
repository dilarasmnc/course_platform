from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import LessonRequest
from catalog.models import Subject

User = get_user_model()

class LessonRequestCreateSerializer(serializers.ModelSerializer):

    class Meta:
        model = LessonRequest
        fields = ("id", "tutor", "subject", "message", "proposed_time")

        def validate_tutor(self, value):
            if getattr(value, "role", None) != "tutor":
                raise serializers.ValidationError("Seçilen kullanıcı eğitmen değil.")
            return value
        
        def validate_subject(self, value):
            if value is None:
                raise serializers.ValidationError("Geçerli bir konu seçin.")
            return value
        
        def create(self, validated_data):
            validated_data["student"] = self.context["request"].user
            return super().create(validated_data)
        
class LessonRequestSerializer(serializers.ModelSerializer):
    student_username = serializers.CharField(source="student.username", read_only=True)
    tutor_username = serializers.CharField(source="tutor.username", read_only=True)
    subject_name = serializers.CharField(source="subject.name", read_only=True)

    class Meta:
        model = LessonRequest
        fields = ("id", "student", "student_username", "tutor", "tutor_username", "subject", "subject_name", "message", "proposed_time", "status", "created_at", "updated_at")

        read_only_fields = ("student", "status", "created_at", "updated_at")

class LessonRequestStatusUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = LessonRequest
        fields = ["status"]
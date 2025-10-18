from django.db import models
from django.conf import settings
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth import get_user_model

class TutorProfile (models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="tutorprofile")
    bio = models.TextField(blank=True)
    hourly_rate = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    rating = models.FloatField(default=0)
    subjects =models.ManyToManyField("catalog.Subject", related_name="tutor_profiles", blank=True)

    def __str__(self):
        # Eğitmenin tam adını ya da username’ini döndür
        return self.user.get_full_name() or self.user.username
    
class StudentProfile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="studentprofile"
    )
    bio = models.TextField(blank=True)
    grade_level = models.CharField(max_length=55, blank=True)

    def __str__(self) -> str:
        return f"StudentProfile<{self.user.username}>w"

User = get_user_model()

@receiver(post_save, sender=User)

def create_profile_for_user(sender, instance, created, **kwargs):
    if not created:
        return
    if instance.role == getattr(User, "TUTOR", "tutor"):
        TutorProfile.objects.create(user=instance)
    else:
        StudentProfile.objects.create(user=instance)
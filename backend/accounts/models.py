from django.contrib.auth.models import AbstractUser
from django.db import models

class User (AbstractUser):
    STUDENT =  "student"
    TUTOR = "tutor"
    ROLE_CHOICES = [(STUDENT, "student"), (TUTOR, "tutor")]
    role = models.CharField(max_length=11, choices=ROLE_CHOICES, default=STUDENT)

    def __str__(self):
        return f"{self.username} ({self.role})"

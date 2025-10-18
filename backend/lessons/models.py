from django.db import models
from django.conf import settings


class LessonRequest(models.Model):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"

    STATUS_CHOICES = [(PENDING, "Pending"), (APPROVED, "Approved"), (REJECTED, "Rejected")]
    
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="lesson_request_sent")
    tutor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="lesson_request_received")
    subject = models.ForeignKey("catalog.Subject", on_delete=models.PROTECT)
    message = models.TextField(blank=True)
    proposed_time = models.DateTimeField(null=True, blank=True)

    status = models.CharField(max_length=11, choices=STATUS_CHOICES, default=PENDING)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.student}->{self.tutor}[{self.subject}] ({self.status})"

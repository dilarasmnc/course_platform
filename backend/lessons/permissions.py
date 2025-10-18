from rest_framework.permissions import BasePermission, SAFE_METHODS

class IsParticipant(BasePermission):
    """
    Objeye yalnızca öğrenci ya da ilgili eğitmen erişebilsin.
    Staff ise her şeye erişir.
    """
    def has_object_permission(self, request, view, obj):
        if request.user.is_staff:
            return True
        return obj.student_id == request.user.id or obj.tutor_id == request.user.id

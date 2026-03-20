from rest_framework.permissions import BasePermission

from .models import UserRole


class IsRecruiterManager(BasePermission):
    """Seul le recruteur-manager peut effectuer cette action."""
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and
            request.user.role == UserRole.RECRUITER_MANAGER
        )


class IsRecruiter(BasePermission):
    """Recruteurs et managers ont accès."""
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and
            request.user.role in (
                UserRole.RECRUITER,
                UserRole.RECRUITER_MANAGER
            )
        )


class IsCandidate(BasePermission):
    """Seuls les candidats peuvent effectuer cette action."""
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and
            request.user.role == UserRole.CANDIDATE
        )


class IsSameAgency(BasePermission):
    """Un recruteur ne peut accéder qu'aux ressources de son propre cabinet."""
    def has_object_permission(self, request, view, obj):
        if not request.user.is_authenticated:
            return False
        # obj peut être une Agency, JobOffer, etc.
        agency = getattr(obj, 'agency', obj)
        return request.user.agency == agency

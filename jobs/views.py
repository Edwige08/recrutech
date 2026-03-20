from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, permissions, viewsets
from rest_framework.exceptions import PermissionDenied

from accounts.permissions import IsCandidate, IsRecruiter, IsRecruiterManager

from .models import Application, JobOffer
from .serializers import ApplicationSerializer, JobOfferSerializer


class JobOfferViewSet(viewsets.ModelViewSet):
    """
    Offres d'emploi.
    - Candidats : lecture des offres publiées uniquement
    - Recruteurs : CRUD sur les offres de leur cabinet
    """
    serializer_class = JobOfferSerializer
    filter_backends  = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'agency']
    search_fields    = ['title', 'description', 'location']
    ordering_fields  = ['created_at', 'title']
    ordering         = ['-created_at']

    def get_queryset(self):
        user = self.request.user
        qs   = JobOffer.objects.select_related('agency', 'recruiter').all()

        # Un candidat ne voit que les offres publiées
        if user.role == 'CANDIDATE':
            return qs.filter(status='PUBLISHED')

        # Un recruteur ne voit que les offres de son cabinet
        if user.role in ('RECRUITER', 'RECRUITER_MANAGER'):
            return qs.filter(agency=user.agency)

        return qs

    def get_permissions(self):
        if self.action in ('list', 'retrieve'):
            # Candidats et recruteurs peuvent lire
            return [permissions.IsAuthenticated()]
        return [IsRecruiter()]

    def perform_create(self, serializer):
        """Le recruteur est automatiquement assigné à l'offre."""
        serializer.save(
            recruiter=self.request.user,
            agency=self.request.user.agency
        )


class ApplicationViewSet(viewsets.ModelViewSet):
    """
    Candidatures.
    - Candidats : créent et consultent leurs propres candidatures
    - Recruteurs : consultent et changent le statut des candidatures
    """
    serializer_class = ApplicationSerializer
    filter_backends  = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['status', 'job_offer']
    ordering         = ['-applied_at']

    def get_queryset(self):
        user = self.request.user

        if user.role == 'CANDIDATE':
            # Un candidat ne voit que ses propres candidatures
            return Application.objects.filter(
                candidate__user=user
            ).select_related('job_offer', 'job_offer__agency', 'candidate')

        if user.role in ('RECRUITER', 'RECRUITER_MANAGER'):
            # Un recruteur voit les candidatures sur les offres de son cabinet
            return Application.objects.filter(
                job_offer__agency=user.agency
            ).select_related('candidate', 'job_offer', 'job_offer__agency')

        return Application.objects.none()

    def get_permissions(self):
        if self.action == 'create':
            return [IsCandidate()]
        if self.action in ('update', 'partial_update'):
            return [IsRecruiter()]
        return [permissions.IsAuthenticated()]

    def perform_create(self, serializer):
        """La candidature est automatiquement liée au profil du candidat connecté."""
        try:
            candidate = self.request.user.candidate_profile
        except Exception:
            raise PermissionDenied("Profil candidat introuvable.")
        serializer.save(candidate=candidate)

    def get_serializer_context(self):
        """Injecte le candidat dans le contexte du serializer."""
        context = super().get_serializer_context()
        if self.request.user.is_authenticated:
            try:
                context['candidate'] = self.request.user.candidate_profile
            except Exception:
                pass
        return context

from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import permissions, viewsets
from rest_framework.decorators import action
from rest_framework.filters import SearchFilter
from rest_framework.response import Response

from accounts.permissions import IsRecruiter, IsRecruiterManager

from .models import Agency
from .serializers import AgencySerializer


class AgencyViewSet(viewsets.ModelViewSet):
    """
    CRUD complet sur les cabinets.
    - Lecture : tout recruteur connecté
    - Écriture : managers uniquement
    """
    serializer_class = AgencySerializer
    filter_backends  = [SearchFilter]
    search_fields    = ['name', 'siret']

    def get_queryset(self):
        # Optimisation anti-N+1 : précharge les membres
        return Agency.objects.prefetch_related('members').all()

    def get_permissions(self):
        if self.action in ('create', 'update', 'partial_update', 'destroy'):
            return [IsRecruiterManager()]
        return [IsRecruiter()]

    @action(detail=True, methods=['get'], url_path='recruiters')
    def recruiters(self, request, pk=None):
        """GET /api/agencies/{id}/recruiters/ — liste les recruteurs du cabinet."""
        agency = self.get_object()
        members = agency.members.filter(
            role__in=['RECRUITER', 'RECRUITER_MANAGER']
        ).select_related('recruiter_profile')
        data = [
            {
                'id':         m.id,
                'email':      m.email,
                'role':       m.role,
                'is_manager': getattr(m, 'recruiter_profile', None) and
                              m.recruiter_profile.is_manager,
            }
            for m in members
        ]
        return Response(data)

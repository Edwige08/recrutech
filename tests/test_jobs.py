import pytest
from rest_framework import status
from rest_framework.test import APIClient

from accounts.models import UserRole
from jobs.models import JobStatus

from .factories import (
    AgencyFactory,
    CandidateProfileFactory,
    JobOfferFactory,
    RecruiterFactory,
    RecruiterManagerFactory,
    UserFactory,
)


def auth_client(user):
    client = APIClient()
    client.force_authenticate(user=user)
    return client


@pytest.mark.django_db
class TestJobOfferAccess:

    def test_candidate_sees_only_published_jobs(self):
        """Un candidat ne voit que les offres publiées."""
        JobOfferFactory(status=JobStatus.PUBLISHED)
        JobOfferFactory(status=JobStatus.DRAFT)
        JobOfferFactory(status=JobStatus.CLOSED)

        user   = UserFactory(role=UserRole.CANDIDATE)
        CandidateProfileFactory(user=user)
        client = auth_client(user)

        response = client.get('/api/jobs/')

        assert response.status_code == status.HTTP_200_OK
        assert response.data['count'] == 1

    def test_recruiter_sees_only_own_agency_jobs(self):
        """Un recruteur ne voit que les offres de son cabinet."""
        agency    = AgencyFactory()
        recruiter = RecruiterManagerFactory(agency=agency)

        # 2 offres du cabinet
        JobOfferFactory(agency=agency, recruiter=recruiter)
        JobOfferFactory(agency=agency, recruiter=recruiter)
        # 1 offre d'un autre cabinet
        JobOfferFactory()

        client   = auth_client(recruiter)
        response = client.get('/api/jobs/')

        assert response.status_code == status.HTTP_200_OK
        assert response.data['count'] == 2

    def test_recruiter_can_create_job_offer(self):
        """Un recruteur peut créer une offre d'emploi."""
        agency    = AgencyFactory()
        recruiter = RecruiterManagerFactory(agency=agency)
        client    = auth_client(recruiter)

        response = client.post('/api/jobs/', {
            'title':       'Développeur Python',
            'description': 'Poste en CDI, télétravail possible.',
            'location':    'Paris',
            'status':      JobStatus.DRAFT,
        })

        assert response.status_code == status.HTTP_201_CREATED
        assert response.data['recruiter'] == recruiter.id

    def test_candidate_cannot_create_job_offer(self):
        """Un candidat ne peut pas créer une offre d'emploi."""
        user   = UserFactory(role=UserRole.CANDIDATE)
        CandidateProfileFactory(user=user)
        client = auth_client(user)

        response = client.post('/api/jobs/', {
            'title':       'Tentative frauduleuse',
            'description': 'Test',
            'status':      JobStatus.PUBLISHED,
        })

        assert response.status_code == status.HTTP_403_FORBIDDEN

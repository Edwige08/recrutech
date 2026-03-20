import pytest
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

from accounts.models import UserRole
from jobs.models import ApplicationStatus, JobStatus

from .factories import (
    AgencyFactory,
    ApplicationFactory,
    CandidateProfileFactory,
    JobOfferFactory,
    RecruiterManagerFactory,
    UserFactory,
)

# ─────────────────────────────────────────────
# CONFIGURATION COMMUNE
# ─────────────────────────────────────────────

@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def candidate_user():
    user    = UserFactory(role=UserRole.CANDIDATE)
    profile = CandidateProfileFactory(user=user)
    return user, profile


@pytest.fixture
def recruiter_manager():
    return RecruiterManagerFactory()


@pytest.fixture
def published_job():
    return JobOfferFactory(status=JobStatus.PUBLISHED)


@pytest.fixture
def draft_job():
    return JobOfferFactory(status=JobStatus.DRAFT)


def auth_client(user):
    """Helper : retourne un client authentifié pour l'utilisateur donné."""
    client = APIClient()
    client.force_authenticate(user=user)
    return client


# ─────────────────────────────────────────────
# TESTS 
# ─────────────────────────────────────────────

@pytest.mark.django_db
class TestApplicationCreation:

    def test_candidate_cannot_apply_to_draft_job(self, candidate_user, draft_job):
        """
        Un candidat ne peut pas postuler à une offre en brouillon.
        """
        user, _ = candidate_user
        client  = auth_client(user)

        response = client.post('/api/applications/', {
            'job_offer':    draft_job.id,
            'cover_letter': 'Tentative sur brouillon.',
        })

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_candidate_cannot_apply_twice_to_same_job(self, candidate_user, published_job):
        """
        Un candidat ne peut pas postuler deux fois à la même offre.
        """
        user, profile = candidate_user
        # Première candidature existante
        ApplicationFactory(candidate=profile, job_offer=published_job)

        client   = auth_client(user)
        response = client.post('/api/applications/', {
            'job_offer':    published_job.id,
            'cover_letter': 'Deuxième tentative.',
        })

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_unauthenticated_user_cannot_apply(self, published_job):
        """
        Un utilisateur non connecté reçoit une erreur 401.
        """
        client   = APIClient()
        response = client.post('/api/applications/', {
            'job_offer': published_job.id,
        })

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_recruiter_cannot_apply(self, published_job):
        """
        Un recruteur ne peut pas déposer de candidature.
        """
        from tests.factories import RecruiterFactory
        recruiter = RecruiterFactory()
        client    = auth_client(recruiter)

        response = client.post('/api/applications/', {
            'job_offer': published_job.id,
        })

        assert response.status_code == status.HTTP_403_FORBIDDEN


# ─────────────────────────────────────────────
# TESTS — Visibilité des candidatures
# ─────────────────────────────────────────────

@pytest.mark.django_db
class TestApplicationVisibility:

    def test_candidate_sees_only_own_applications(self, candidate_user):
        """Un candidat ne voit que ses propres candidatures."""
        user, profile = candidate_user
        # Sa candidature
        ApplicationFactory(candidate=profile)
        # Candidature d'un autre candidat
        ApplicationFactory()

        client   = auth_client(user)
        response = client.get('/api/applications/')

        assert response.status_code == status.HTTP_200_OK
        assert response.data['count'] == 1

    def test_recruiter_sees_applications_for_own_agency(self):
        """Un recruteur ne voit que les candidatures sur les offres de son cabinet."""
        agency    = AgencyFactory()
        recruiter = RecruiterManagerFactory(agency=agency)
        job       = JobOfferFactory(agency=agency, recruiter=recruiter)

        # Candidature sur l'offre du cabinet
        ApplicationFactory(job_offer=job)
        # Candidature sur une offre d'un autre cabinet
        ApplicationFactory()

        client   = auth_client(recruiter)
        response = client.get('/api/applications/')

        assert response.status_code == status.HTTP_200_OK
        assert response.data['count'] == 1


# ─────────────────────────────────────────────
# TESTS — Changement de statut
# ─────────────────────────────────────────────

@pytest.mark.django_db
class TestApplicationStatus:

    def test_recruiter_can_update_application_status(self):
        """Un recruteur peut changer le statut d'une candidature."""
        agency      = AgencyFactory()
        manager     = RecruiterManagerFactory(agency=agency)
        job         = JobOfferFactory(agency=agency, recruiter=manager)
        application = ApplicationFactory(
            job_offer=job,
            status=ApplicationStatus.PENDING
        )

        client   = auth_client(manager)
        response = client.patch(f'/api/applications/{application.id}/', {
            'status': ApplicationStatus.ACCEPTED,
        })

        assert response.status_code == status.HTTP_200_OK
        assert response.data['status'] == ApplicationStatus.ACCEPTED

    def test_candidate_cannot_change_application_status(self, candidate_user):
        """Un candidat ne peut pas modifier le statut de sa candidature."""
        user, profile = candidate_user
        application   = ApplicationFactory(candidate=profile)

        client   = auth_client(user)
        response = client.patch(f'/api/applications/{application.id}/', {
            'status': ApplicationStatus.ACCEPTED,
        })

        assert response.status_code == status.HTTP_403_FORBIDDEN

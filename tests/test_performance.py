import pytest
from django.test import override_settings
from django.db import connection, reset_queries
from rest_framework.test import APIClient

from tests.factories import (
    AgencyFactory, RecruiterManagerFactory,
    JobOfferFactory, CandidateProfileFactory,
    ApplicationFactory, UserFactory
)
from accounts.models import UserRole
from jobs.models import JobStatus


def auth_client(user):
    client = APIClient()
    client.force_authenticate(user=user)
    return client


@pytest.mark.django_db
class TestQueryCount:
    """
    Vérifie que le nombre de requêtes SQL ne croît pas
    avec le nombre d'objets retournés (anti-N+1).
    """

    @override_settings(DEBUG=True)
    def test_job_list_query_count_is_constant(self):
        """
        Peu importe le nombre d'offres, le nombre de requêtes
        SQL doit rester constant (pas de N+1).
        """
        agency    = AgencyFactory()
        recruiter = RecruiterManagerFactory(agency=agency)

        for _ in range(10):
            JobOfferFactory(
                agency=agency,
                recruiter=recruiter,
                status=JobStatus.PUBLISHED
            )

        client = auth_client(recruiter)

        reset_queries()
        response = client.get('/api/jobs/')
        query_count = len(connection.queries)

        assert response.status_code == 200
        assert query_count <= 4, (
            f"Trop de requêtes SQL : {query_count}. "
            f"Requêtes : {[q['sql'][:80] for q in connection.queries]}"
        )

    @override_settings(DEBUG=True)
    def test_application_list_query_count_is_constant(self):
        """Le listing des candidatures ne doit pas générer de N+1."""
        user    = UserFactory(role=UserRole.CANDIDATE)
        profile = CandidateProfileFactory(user=user)

        for _ in range(8):
            ApplicationFactory(candidate=profile)

        client = auth_client(user)

        reset_queries()
        response = client.get('/api/applications/')
        query_count = len(connection.queries)

        assert response.status_code == 200
        assert query_count <= 4, (
            f"Trop de requêtes SQL : {query_count}."
        )
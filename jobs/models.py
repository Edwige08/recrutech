from django.conf import settings
from django.db import models


class JobStatus(models.TextChoices):
    DRAFT     = 'DRAFT',     'Brouillon'
    PUBLISHED = 'PUBLISHED', 'Publiée'
    CLOSED    = 'CLOSED',    'Fermée'


class ApplicationStatus(models.TextChoices):
    PENDING   = 'PENDING',   'En attente'
    REVIEWED  = 'REVIEWED',  'En cours d\'examen'
    ACCEPTED  = 'ACCEPTED',  'Acceptée'
    REJECTED  = 'REJECTED',  'Refusée'


class JobOffer(models.Model):
    title       = models.CharField(max_length=255)
    description = models.TextField()
    location    = models.CharField(max_length=255, blank=True)
    agency      = models.ForeignKey(
        'agencies.Agency', on_delete=models.CASCADE, related_name='job_offers', db_index=True
    )
    recruiter   = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, related_name='posted_jobs'
    )
    status      = models.CharField(
        max_length=20, choices=JobStatus.choices, default=JobStatus.DRAFT, db_index=True
    )
    created_at  = models.DateTimeField(auto_now_add=True)
    updated_at  = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} — {self.agency}"


class Application(models.Model):
    candidate   = models.ForeignKey(
        'accounts.CandidateProfile', on_delete=models.CASCADE,
        related_name='applications'
    )
    job_offer   = models.ForeignKey(
        JobOffer, on_delete=models.CASCADE, related_name='applications'
    )
    status      = models.CharField(
        max_length=20, choices=ApplicationStatus.choices,
        default=ApplicationStatus.PENDING,
        db_index=True
    )
    cover_letter = models.TextField(blank=True)
    applied_at   = models.DateTimeField(auto_now_add=True)

    class Meta:
        # Un candidat ne peut postuler qu'une fois par offre
        unique_together = ('candidate', 'job_offer')
        ordering = ['-applied_at']

    def __str__(self):
        return f"{self.candidate} → {self.job_offer}"

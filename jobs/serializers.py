from rest_framework import serializers

from agencies.serializers import AgencyLightSerializer

from .models import Application, JobOffer


class JobOfferSerializer(serializers.ModelSerializer):
    """Sérialisation d'une offre d'emploi."""
    agency_detail    = AgencyLightSerializer(source='agency', read_only=True)
    recruiter_email  = serializers.EmailField(source='recruiter.email', read_only=True)

    class Meta:
        model  = JobOffer
        fields = (
            'id', 'title', 'description', 'location',
            'status', 'created_at', 'updated_at',
            'agency', 'agency_detail',
            'recruiter', 'recruiter_email',
        )
        read_only_fields = ('id', 'created_at', 'updated_at', 'recruiter')
        # `agency` en écriture, `agency_detail` en lecture
        extra_kwargs = {
            'agency': {'write_only': True, 'required': False}
        }


class ApplicationSerializer(serializers.ModelSerializer):
    """Sérialisation d'une candidature."""
    candidate_name  = serializers.SerializerMethodField()
    job_offer_title = serializers.CharField(source='job_offer.title', read_only=True)

    class Meta:
        model  = Application
        fields = (
            'id', 'candidate', 'candidate_name',
            'job_offer', 'job_offer_title',
            'status', 'cover_letter', 'applied_at',
        )
        read_only_fields = ('id', 'applied_at', 'candidate')

    def get_candidate_name(self, obj):
        return f"{obj.candidate.first_name} {obj.candidate.last_name}"

    def validate(self, attrs):
        """
        Vérifie :
        1. L'offre doit être publiée
        2. Le candidat ne peut pas postuler deux fois à la même offre
        """
        job_offer = attrs.get('job_offer')

        if job_offer and job_offer.status != 'PUBLISHED':
            raise serializers.ValidationError(
                "Vous ne pouvez postuler qu'à une offre publiée."
            )

        # Le candidat est injecté depuis la vue via le contexte
        candidate = self.context.get('candidate')
        if candidate and job_offer:
            already_applied = Application.objects.filter(
                candidate=candidate,
                job_offer=job_offer
            ).exists()
            if already_applied:
                raise serializers.ValidationError(
                    "Vous avez déjà postulé à cette offre."
                )

        return attrs

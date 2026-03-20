from rest_framework import serializers

from .models import Agency


class AgencySerializer(serializers.ModelSerializer):
    """Sérialisation complète d'un cabinet."""
    # Champ calculé : nombre de recruteurs dans le cabinet
    recruiter_count = serializers.SerializerMethodField()

    class Meta:
        model  = Agency
        fields = ('id', 'name', 'siret', 'address', 'created_at', 'recruiter_count')
        read_only_fields = ('id', 'created_at')

    def get_recruiter_count(self, obj):
        return obj.members.count()


class AgencyLightSerializer(serializers.ModelSerializer):
    """Version allégée pour les listes imbriquées — évite le N+1."""
    class Meta:
        model  = Agency
        fields = ('id', 'name')

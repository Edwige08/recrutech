from django.contrib.auth import get_user_model
from rest_framework import serializers

from .models import CandidateProfile, RecruiterProfile, UserRole

User = get_user_model()


class RegisterCandidateSerializer(serializers.ModelSerializer):
    """Inscription d'un candidat."""
    password   = serializers.CharField(write_only=True, min_length=8)
    first_name = serializers.CharField()
    last_name  = serializers.CharField()

    class Meta:
        model  = User
        fields = ('email', 'password', 'first_name', 'last_name')

    def create(self, validated_data):
        first_name = validated_data.pop('first_name')
        last_name  = validated_data.pop('last_name')

        user = User.objects.create_user(
            role=UserRole.CANDIDATE,
            **validated_data
        )
        # Création automatique du profil candidat
        CandidateProfile.objects.create(
            user=user,
            first_name=first_name,
            last_name=last_name
        )
        return user


class RegisterRecruiterSerializer(serializers.ModelSerializer):
    """
    Inscription d'un recruteur — réservée au manager.
    Le recruteur est rattaché au cabinet du manager qui le crée.
    """
    password   = serializers.CharField(write_only=True, min_length=8)
    is_manager = serializers.BooleanField(default=False)

    class Meta:
        model  = User
        fields = ('email', 'password', 'is_manager')

    def create(self, validated_data):
        is_manager    = validated_data.pop('is_manager', False)
        # Le cabinet est injecté depuis la vue (request.user.agency)
        agency        = self.context['agency']
        role          = (
            UserRole.RECRUITER_MANAGER if is_manager
            else UserRole.RECRUITER
        )
        user = User.objects.create_user(
            role=role,
            agency=agency,
            **validated_data
        )
        RecruiterProfile.objects.create(
            user=user,
            is_manager=is_manager
        )
        return user


class UserMeSerializer(serializers.ModelSerializer):
    """Retourne les infos de l'utilisateur connecté."""
    class Meta:
        model  = User
        fields = ('id', 'email', 'role', 'agency', 'is_active')
        read_only_fields = fields

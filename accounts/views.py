from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView

from .permissions import IsRecruiterManager
from .serializers import (
    RegisterCandidateSerializer,
    RegisterRecruiterSerializer,
    UserMeSerializer,
)


class RegisterCandidateView(APIView):
    """
    POST /api/auth/register/candidate/
    Ouvert à tous — un candidat s'inscrit lui-même.
    """
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterCandidateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(
            {'detail': 'Compte candidat créé avec succès.'},
            status=status.HTTP_201_CREATED
        )


class RegisterRecruiterView(APIView):
    """
    POST /api/auth/register/recruiter/
    Réservé au manager — crée un recruteur dans son cabinet.
    """
    permission_classes = [IsRecruiterManager]

    def post(self, request):
        serializer = RegisterRecruiterSerializer(
            data=request.data,
            context={'agency': request.user.agency}
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(
            {'detail': 'Compte recruteur créé avec succès.'},
            status=status.HTTP_201_CREATED
        )


class MeView(APIView):
    """
    GET /api/auth/me/
    Retourne le profil de l'utilisateur connecté.
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        serializer = UserMeSerializer(request.user)
        return Response(serializer.data)

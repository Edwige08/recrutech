from django.urls import path
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

from .views import MeView, RegisterCandidateView, RegisterRecruiterView

urlpatterns = [
    # Authentification JWT
    path('login/',         TokenObtainPairView.as_view(),  name='token_obtain'),
    path('token/refresh/', TokenRefreshView.as_view(),     name='token_refresh'),
    # Inscription
    path('register/candidate/', RegisterCandidateView.as_view(), name='register_candidate'),
    path('register/recruiter/', RegisterRecruiterView.as_view(), name='register_recruiter'),
    # Profil courant
    path('me/',            MeView.as_view(),               name='me'),
]

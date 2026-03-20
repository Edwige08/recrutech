from django.contrib.auth.models import (
    AbstractBaseUser,
    BaseUserManager,
    PermissionsMixin,
)
from django.db import models


class UserRole(models.TextChoices):
    CANDIDATE         = 'CANDIDATE',         'Candidat'
    RECRUITER         = 'RECRUITER',         'Recruteur'
    RECRUITER_MANAGER = 'RECRUITER_MANAGER', 'Recruteur manager'


class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("L'adresse email est obligatoire.")
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('role', UserRole.RECRUITER_MANAGER)  # rôle par défaut
        return self.create_user(email, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    email      = models.EmailField(unique=True)
    role       = models.CharField(max_length=20, choices=UserRole.choices)
    agency     = models.ForeignKey(
        'agencies.Agency',
        null=True, blank=True,
        on_delete=models.SET_NULL,
        related_name='members'
    )
    is_active  = models.BooleanField(default=True)
    is_staff   = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    USERNAME_FIELD  = 'email'
    REQUIRED_FIELDS = ['role']

    objects = UserManager()

    class Meta:
        verbose_name = 'utilisateur'

    def __str__(self):
        return f"{self.email} ({self.role})"


class RecruiterProfile(models.Model):
    user       = models.OneToOneField(
        User, on_delete=models.CASCADE, related_name='recruiter_profile'
    )
    phone      = models.CharField(max_length=20, blank=True)
    is_manager = models.BooleanField(default=False)

    def __str__(self):
        return f"Recruteur : {self.user.email}"


class CandidateProfile(models.Model):
    user       = models.OneToOneField(
        User, on_delete=models.CASCADE, related_name='candidate_profile'
    )
    first_name = models.CharField(max_length=100)
    last_name  = models.CharField(max_length=100)
    cv_url     = models.URLField(blank=True)
    bio        = models.TextField(blank=True)

    def __str__(self):
        return f"{self.first_name} {self.last_name}"

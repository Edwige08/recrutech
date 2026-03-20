import factory
from factory.django import DjangoModelFactory
from faker import Faker

from accounts.models import CandidateProfile, RecruiterProfile, User, UserRole
from agencies.models import Agency
from jobs.models import Application, ApplicationStatus, JobOffer, JobStatus

fake = Faker('fr_FR')


class AgencyFactory(DjangoModelFactory):
    class Meta:
        model = Agency

    name  = factory.LazyFunction(lambda: fake.company())
    siret = factory.LazyFunction(lambda: fake.numerify('##############'))


class UserFactory(DjangoModelFactory):
    class Meta:
        model = User
        skip_postgeneration_save = True

    email    = factory.LazyFunction(lambda: fake.unique.email())
    password = factory.PostGenerationMethodCall('set_password', 'testpass123')
    role     = UserRole.CANDIDATE
    is_active = True


class RecruiterManagerFactory(UserFactory):
    role   = UserRole.RECRUITER_MANAGER
    agency = factory.SubFactory(AgencyFactory)


class RecruiterFactory(UserFactory):
    role   = UserRole.RECRUITER
    agency = factory.SubFactory(AgencyFactory)


class CandidateProfileFactory(DjangoModelFactory):
    class Meta:
        model = CandidateProfile

    user       = factory.SubFactory(UserFactory)
    first_name = factory.LazyFunction(lambda: fake.first_name())
    last_name  = factory.LazyFunction(lambda: fake.last_name())


class JobOfferFactory(DjangoModelFactory):
    class Meta:
        model = JobOffer

    title       = factory.LazyFunction(lambda: fake.job())
    description = factory.LazyFunction(lambda: fake.text(max_nb_chars=300))
    location    = factory.LazyFunction(lambda: fake.city())
    agency      = factory.SubFactory(AgencyFactory)
    recruiter   = factory.SubFactory(RecruiterFactory)
    status      = JobStatus.PUBLISHED


class ApplicationFactory(DjangoModelFactory):
    class Meta:
        model = Application

    candidate    = factory.SubFactory(CandidateProfileFactory)
    job_offer    = factory.SubFactory(JobOfferFactory)
    status       = ApplicationStatus.PENDING
    cover_letter = factory.LazyFunction(lambda: fake.text(max_nb_chars=200))

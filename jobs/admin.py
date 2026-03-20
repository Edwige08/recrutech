from django.contrib import admin

from .models import Application, JobOffer


@admin.register(JobOffer)
class JobOfferAdmin(admin.ModelAdmin):
    list_display  = ('title', 'agency', 'recruiter', 'status', 'created_at')
    list_filter   = ('status', 'agency')
    search_fields = ('title',)


@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ('candidate', 'job_offer', 'status', 'applied_at')
    list_filter  = ('status',)

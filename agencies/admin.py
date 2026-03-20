from django.contrib import admin

from .models import Agency


@admin.register(Agency)
class AgencyAdmin(admin.ModelAdmin):
    list_display  = ('name', 'siret', 'created_at')
    search_fields = ('name', 'siret')


from django.contrib import admin
from .models import Profile, JobListing, Application

@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('name', 'email')

@admin.register(JobListing)
class JobListingAdmin(admin.ModelAdmin):
    list_display = ('title', 'company', 'source', 'created_at')
    list_filter = ('source', 'created_at')
    search_fields = ('title', 'company')

@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ('job', 'status', 'applied_at')
    list_filter = ('status',)

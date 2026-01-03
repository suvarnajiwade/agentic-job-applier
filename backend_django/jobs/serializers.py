from rest_framework import serializers
from .models import JobListing, Application, Profile

class JobListingSerializer(serializers.ModelSerializer):
    status = serializers.CharField(write_only=True, required=False, default='pending')

    class Meta:
        model = JobListing
        fields = '__all__'

    def create(self, validated_data):
        status = validated_data.pop('status', 'pending')
        
        # specific logic to handle unique URL constraint - update if exists
        url = validated_data.get('url')
        job, created = JobListing.objects.update_or_create(
            url=url,
            defaults=validated_data
        )

        # Create or update Application status
        Application.objects.update_or_create(
            job=job,
            defaults={'status': status}
        )
        
        return job

class ApplicationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Application
        fields = '__all__'

class ProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = Profile
        fields = '__all__'

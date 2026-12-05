
from rest_framework import serializers
from .models import (
    Project,
    Blog,
    Media,
    Volunteer,
    ContactMessage,
    Donation,
)


class ProjectSerializer(serializers.ModelSerializer):
    class Meta:
        model = Project
        fields = "__all__"


class BlogSerializer(serializers.ModelSerializer):
    class Meta:
        model = Blog
        fields = "__all__"


class MediaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Media
        fields = "__all__"


class VolunteerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Volunteer
        fields = [
            "id",
            "full_name",
            "email",
            "phone",
            "skills",
            "availability",
            "message",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]


class ContactMessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ContactMessage
        fields = [
            "id",
            "full_name",
            "email",
            "subject",
            "message",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]


class DonationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Donation
        fields = [
            "id",
            "full_name",
            "email",
            "donation_type",
            "amount",
            "project",
            "payment_id",
            "paypal_subscription_id",
            "subscription_status",
            "payment_status",
            "created_at",
        ]
        read_only_fields = fields


from rest_framework import generics
from rest_framework.permissions import AllowAny

from .models import (
    Project,
    Blog,
    Media,
    Volunteer,
    ContactMessage,
)
from .serializers import (
    ProjectSerializer,
    BlogSerializer,
    MediaSerializer,
    VolunteerSerializer,
    ContactMessageSerializer,
)


class ProjectListAPI(generics.ListAPIView):
    queryset = Project.objects.filter(status__in=["ongoing", "completed", "upcoming"])
    serializer_class = ProjectSerializer
    permission_classes = [AllowAny]


class BlogListAPI(generics.ListAPIView):
    queryset = Blog.objects.filter(is_published=True)
    serializer_class = BlogSerializer
    permission_classes = [AllowAny]


class MediaListAPI(generics.ListAPIView):
    queryset = Media.objects.filter(is_published=True)
    serializer_class = MediaSerializer
    permission_classes = [AllowAny]


class VolunteerCreateAPI(generics.CreateAPIView):
    queryset = Volunteer.objects.all()
    serializer_class = VolunteerSerializer
    permission_classes = [AllowAny]


class ContactMessageCreateAPI(generics.CreateAPIView):
    queryset = ContactMessage.objects.all()
    serializer_class = ContactMessageSerializer
    permission_classes = [AllowAny]

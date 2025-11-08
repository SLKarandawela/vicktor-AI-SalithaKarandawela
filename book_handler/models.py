import uuid

from django.db import models


class Book(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200)
    author = models.CharField(max_length=512)
    publisher = models.CharField(max_length=512, blank=True)
    publication_date = models.DateField(null=True, blank=True)
    isbn = models.CharField(max_length=32, blank=True, unique=True)
    cover_photo = models.ImageField(upload_to='cover_photos/', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)



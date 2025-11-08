from rest_framework import serializers

from book_handler.models import Book


class BookSerializer(serializers.ModelSerializer):
    class Meta:
        model = Book
        fields = [
            "id", "name", "author", "publisher", "publication_date", "isbn","cover_photo","created_at","updated_at"
        ]
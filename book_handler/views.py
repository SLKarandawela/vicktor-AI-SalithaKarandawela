from django.http import HttpResponseNotAllowed
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.db.models import Q
from rest_framework.decorators import api_view, parser_classes
from rest_framework.parsers import JSONParser, MultiPartParser, FormParser
from rest_framework.response import Response

from helpers.endpoint_helper import paginate_data, order_data
from serializers.book import BookSerializer
from .models import Book


@api_view(["GET", "POST"])
@parser_classes([JSONParser])
def books_dispatch(request):
    if request.method == "GET":
        return list_books(request)
    if request.method == "POST":
        return create_book(request)
    return HttpResponseNotAllowed(["GET", "POST"])


@api_view(["GET", "PUT", "PATCH", "DELETE"])
@parser_classes([JSONParser])
def books_paramed_dispatch(request, book_id):
    print(request, book_id)
    if request.method == "GET":
        return retrieve_book(request, book_id)
    if request.method in ("PUT", "PATCH"):
        return update_book(request, book_id)
    if request.method == "DELETE":
        return delete_book(request, book_id)
    return HttpResponseNotAllowed(["GET", "PUT", "PATCH", "DELETE"])


def create_book(request):
    """
    Create a new book.
    """
    serializer = BookSerializer(data=request.data)
    if serializer.is_valid():
        try:
            book = serializer.save()
        except Exception as e:
            # Map unique ISBN violations to 409
            if "unique" in str(e).lower() and "isbn" in str(e).lower():
                return Response({"error": {"message": "ISBN already exists"}}, status=409)
            raise
        resp = Response(BookSerializer(book).data, status=201)
        resp["Location"] = f"/api/v1/books/{book.id}/"
        return resp
    return Response({"error": serializer.errors}, status=400)


def list_books(request):
    """
    List all books, with optional search and ordering, and pagination.
    """
    qs = Book.objects.all()
    search = request.GET.get("search", "").strip()
    if search:
        qs = qs.filter(
            Q(name__icontains=search)
            | Q(author__icontains=search)
            | Q(publisher__icontains=search)
            | Q(isbn__icontains=search)
        )

    qs = order_data(qs, request.GET.get("ordering"))

    page_qs, page_meta = paginate_data(request._request, qs)

    return Response(
        {
            "data": BookSerializer(page_qs, many=True).data,
            "page": page_meta,
            "sort": request.GET.get("ordering"),
            "search": search or None,
        },
        status=200,
    )


def retrieve_book(request, book_id):
    """
    Retrieve a single book by ID.
    """
    book = get_object_or_404(Book, id=book_id)
    return Response(BookSerializer(book).data, status=200)


def update_book(request, book_id):
    """
    Update an existing book (PUT full, PATCH partial).
    """
    book = get_object_or_404(Book, id=book_id)
    partial = request.method == "PATCH"
    serializer = BookSerializer(book, data=request.data, partial=partial)
    if serializer.is_valid():
        try:
            book = serializer.save()
        except Exception as e:
            if "unique" in str(e).lower() and "isbn" in str(e).lower():
                return Response({"error": {"message": "ISBN already exists"}}, status=409)
            raise
        return Response(BookSerializer(book).data, status=200)
    return Response({"error": serializer.errors}, status=400)


def delete_book(request, book_id):
    print("CALLING")
    """
    Delete a book.
    """
    book = get_object_or_404(Book, id=book_id)
    print(book)
    book.delete()
    return Response(status=204)


@parser_classes([MultiPartParser, FormParser])
def upload_cover(request, book_id):
    book = get_object_or_404(Book, id=book_id)
    file = request.data.get("file")
    if not file:
        return Response({"error": {"message": "file required"}}, status=400)
    if getattr(file, "size", 0) > 10 * 1024 * 1024:
        return Response({"error": {"message": "Max 10MB"}}, status=413)

    # Ensure the field name matches your model (changed to cover_photo to match serializer/docstring)
    book.cover_photo = file
    book.updated_at = timezone.now()
    book.save(update_fields=["cover_photo", "updated_at"])
    return Response(BookSerializer(book).data, status=200)

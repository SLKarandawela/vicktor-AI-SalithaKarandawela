from django.urls import path
from . import views

urlpatterns = [
    # POST /api/v1/books/ — create
    path("books/", views.books_dispatch, name="create_book"),

    # GET /api/v1/books/ — list
    path("books/", views.books_dispatch, name="list_books"),

    # GET /api/v1/books/{id}/ — retrieve
    path("books/<uuid:book_id>/", views.books_paramed_dispatch, name="retrieve_book"),

    # PUT/PATCH /api/v1/books/{id}/ — update
    path("books/<uuid:book_id>/", views.books_paramed_dispatch, name="update_book"),

    # DELETE /api/v1/books/{id}/ — delete
    path("books/<uuid:book_id>/", views.books_paramed_dispatch, name="delete_book"),

    # PUT /api/v1/books/{id}/cover/ — upload/replace cover
    path("books/<uuid:book_id>/cover/", views.books_paramed_dispatch, name="upload_cover"),
]

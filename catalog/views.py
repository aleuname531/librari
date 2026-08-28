from django.db import IntegrityError, transaction
from django.db.models import Q
from rest_framework import permissions, status, viewsets
from rest_framework.response import Response
from .models import Author, Bookmark, Book, Category, Favorite, Note, ReadingProgress, UserLibrary
from .permissions import IsAdminOrReadOnly
from .serializers import AdminBookSerializer, AuthorSerializer, BookmarkSerializer, BookSerializer, CategorySerializer, FavoriteSerializer, NoteSerializer, ReadingProgressSerializer, UserLibrarySerializer

class BookViewSet(viewsets.ModelViewSet):
    serializer_class = BookSerializer
    permission_classes = [IsAdminOrReadOnly]

    def get_serializer_class(self):
        if self.request.user and self.request.user.is_staff and self.action in {"create", "update", "partial_update"}:
            return AdminBookSerializer
        return BookSerializer

    def get_queryset(self):
        queryset = Book.objects.select_related("author").prefetch_related("categories")
        if not (self.request.user and self.request.user.is_staff):
            queryset = queryset.filter(is_published=True)
        search = self.request.query_params.get("search")
        category = self.request.query_params.get("category")
        language = self.request.query_params.get("language")
        book_format = self.request.query_params.get("format")
        featured = self.request.query_params.get("featured")
        if search:
            queryset = queryset.filter(Q(title__icontains=search) | Q(author__name__icontains=search))
        if category:
            queryset = queryset.filter(categories__slug=category)
        if language:
            queryset = queryset.filter(language__iexact=language)
        if book_format:
            queryset = queryset.filter(format=book_format)
        if featured in {"true", "1"}:
            queryset = queryset.filter(is_featured=True)
        elif featured in {"false", "0"}:
            queryset = queryset.filter(is_featured=False)
        return queryset.distinct()

class AuthorViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Author.objects.all()
    serializer_class = AuthorSerializer
    permission_classes = [permissions.AllowAny]

class CategoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [permissions.AllowAny]

class OwnedModelViewSet(viewsets.ModelViewSet):
    permission_classes = [permissions.IsAuthenticated]
    owner_field = "user"

    def get_queryset(self):
        return self.queryset.filter(**{self.owner_field: self.request.user})

    def perform_create(self, serializer):
        serializer.save(**{self.owner_field: self.request.user})


class UserProgressViewSet(OwnedModelViewSet):
    def create(self, request, *args, **kwargs):
        book_id = request.data.get("book")
        instance = self.get_queryset().filter(book_id=book_id).first()
        serializer = self.get_serializer(instance, data=request.data, partial=instance is not None)
        serializer.is_valid(raise_exception=True)
        if instance is None:
            try:
                with transaction.atomic():
                    self.perform_create(serializer)
            except IntegrityError:
                return Response(
                    {"detail": "Progresi u ndryshua nga një kërkesë tjetër."},
                    status=status.HTTP_409_CONFLICT,
                )
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_200_OK)

class UserLibraryViewSet(OwnedModelViewSet):
    queryset = UserLibrary.objects.select_related("book", "book__author").prefetch_related("book__categories")
    serializer_class = UserLibrarySerializer

class FavoriteViewSet(OwnedModelViewSet):
    queryset = Favorite.objects.select_related("book", "book__author").prefetch_related("book__categories")
    serializer_class = FavoriteSerializer

class ReadingProgressViewSet(UserProgressViewSet):
    queryset = ReadingProgress.objects.select_related("book", "book__author").prefetch_related("book__categories")
    serializer_class = ReadingProgressSerializer

class BookmarkViewSet(OwnedModelViewSet):
    queryset = Bookmark.objects.all()
    serializer_class = BookmarkSerializer

class NoteViewSet(OwnedModelViewSet):
    queryset = Note.objects.all()
    serializer_class = NoteSerializer

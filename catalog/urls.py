from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import AuthorViewSet, BookmarkViewSet, BookViewSet, CategoryViewSet, FavoriteViewSet, NoteViewSet, ReadingProgressViewSet, UserLibraryViewSet

router = DefaultRouter()
router.register("books", BookViewSet, basename="book")
router.register("authors", AuthorViewSet)
router.register("categories", CategoryViewSet)
router.register("my-library", UserLibraryViewSet, basename="my-library")
router.register("favorites", FavoriteViewSet, basename="favorite")
router.register("progress", ReadingProgressViewSet, basename="progress")
router.register("bookmarks", BookmarkViewSet, basename="bookmark")
router.register("notes", NoteViewSet, basename="note")

urlpatterns = [path("", include(router.urls))]

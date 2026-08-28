from django.contrib import admin
from .models import Author, Bookmark, Book, Category, Favorite, Note, ReadingProgress, UserLibrary

@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ("title", "author", "format", "is_published", "is_featured")
    list_filter = ("format", "is_published", "is_featured", "categories")
    search_fields = ("title", "author__name")
    prepopulated_fields = {"slug": ("title",)}
    filter_horizontal = ("categories",)

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    prepopulated_fields = {"slug": ("name",)}

admin.site.register(Author)
admin.site.register(UserLibrary)
admin.site.register(Favorite)
admin.site.register(ReadingProgress)
admin.site.register(Bookmark)
admin.site.register(Note)

from rest_framework import serializers
from pathlib import Path
from .models import Author, Bookmark, Book, Category, Favorite, Note, ReadingProgress, UserLibrary

MAX_COVER_SIZE = 5 * 1024 * 1024
MAX_BOOK_FILE_SIZE = 100 * 1024 * 1024

def validate_upload(upload, allowed_types, allowed_extensions, max_size, field_name):
    if not upload:
        return
    if upload.size > max_size:
        raise serializers.ValidationError({field_name: "Skedari është shumë i madh."})
    if getattr(upload, "content_type", None) not in allowed_types:
        raise serializers.ValidationError({field_name: "Tipi i skedarit nuk lejohet."})
    if Path(upload.name).suffix.lower() not in allowed_extensions:
        raise serializers.ValidationError({field_name: "Ekstensioni i skedarit nuk lejohet."})
    upload.seek(0)
    header = upload.read(12)
    upload.seek(0)
    if field_name == "cover":
        valid_signature = header.startswith((b"\x89PNG", b"\xff\xd8\xff", b"RIFF"))
    elif field_name == "ebook_file":
        valid_signature = header.startswith((b"%PDF-", b"PK"))
    else:
        valid_signature = header.startswith((b"ID3", b"\xff\xfb", b"\xff\xf3", b"\xff\xf2", b"OggS", b"RIFF")) or b"ftyp" in header[4:12]
    if not valid_signature:
        raise serializers.ValidationError({field_name: "Përmbajtja e skedarit nuk përputhet me tipin e lejuar."})

class AuthorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Author
        fields = ("id", "name", "biography")

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ("id", "name", "slug")

class BookSerializer(serializers.ModelSerializer):
    author = AuthorSerializer(read_only=True)
    categories = CategorySerializer(many=True, read_only=True)

    class Meta:
        model = Book
        fields = ("id", "title", "slug", "description", "author", "categories", "language", "format", "cover", "ebook_file", "audio_file", "published_date", "duration_minutes", "page_count", "is_featured")

    def validate(self, attrs):
        book_format = attrs.get("format", getattr(self.instance, "format", None))
        ebook_file = attrs.get("ebook_file", getattr(self.instance, "ebook_file", None))
        audio_file = attrs.get("audio_file", getattr(self.instance, "audio_file", None))

        if book_format in (Book.Format.EBOOK, Book.Format.BOTH) and not ebook_file:
            raise serializers.ValidationError({"ebook_file": "Skedari ebook kërkohet për këtë format."})
        if book_format in (Book.Format.AUDIOBOOK, Book.Format.BOTH) and not audio_file:
            raise serializers.ValidationError({"audio_file": "Skedari audio kërkohet për këtë format."})
        if book_format in (Book.Format.AUDIOBOOK, Book.Format.BOTH) and not attrs.get("duration_minutes", getattr(self.instance, "duration_minutes", None)):
            raise serializers.ValidationError({"duration_minutes": "Kohëzgjatja kërkohet për audiolibrat."})
        validate_upload(attrs.get("cover"), {"image/jpeg", "image/png", "image/webp"}, {".jpg", ".jpeg", ".png", ".webp"}, MAX_COVER_SIZE, "cover")
        validate_upload(attrs.get("ebook_file"), {"application/pdf", "application/epub+zip"}, {".pdf", ".epub"}, MAX_BOOK_FILE_SIZE, "ebook_file")
        validate_upload(attrs.get("audio_file"), {"audio/mpeg", "audio/mp4", "audio/ogg", "audio/wav"}, {".mp3", ".m4a", ".ogg", ".wav"}, MAX_BOOK_FILE_SIZE, "audio_file")
        return attrs


class AdminBookSerializer(BookSerializer):
    author = serializers.PrimaryKeyRelatedField(queryset=Author.objects.all())
    categories = serializers.PrimaryKeyRelatedField(queryset=Category.objects.all(), many=True, required=False)

    class Meta(BookSerializer.Meta):
        fields = BookSerializer.Meta.fields + ("is_published",)

class PublishedBookSerializerMixin:
    def validate_book(self, book):
        if not book.is_published:
            raise serializers.ValidationError("Ky libër nuk është publikuar ende.")
        return book


class UserLibrarySerializer(PublishedBookSerializerMixin, serializers.ModelSerializer):
    book_detail = BookSerializer(source="book", read_only=True)

    class Meta:
        model = UserLibrary
        fields = ("id", "book", "book_detail", "added_at")
        read_only_fields = ("added_at",)

    def validate_book(self, book):
        book = super().validate_book(book)
        user = self.context["request"].user
        if self.instance is None and UserLibrary.objects.filter(user=user, book=book).exists():
            raise serializers.ValidationError("Ky libër është tashmë në bibliotekën tënde.")
        return book

class FavoriteSerializer(PublishedBookSerializerMixin, serializers.ModelSerializer):
    book_detail = BookSerializer(source="book", read_only=True)

    class Meta:
        model = Favorite
        fields = ("id", "book", "book_detail", "added_at")
        read_only_fields = ("added_at",)

    def validate_book(self, book):
        book = super().validate_book(book)
        user = self.context["request"].user
        if self.instance is None and Favorite.objects.filter(user=user, book=book).exists():
            raise serializers.ValidationError("Ky libër është tashmë te të preferuarat.")
        return book

class ReadingProgressSerializer(PublishedBookSerializerMixin, serializers.ModelSerializer):
    book_detail = BookSerializer(source="book", read_only=True)

    class Meta:
        model = ReadingProgress
        fields = ("id", "book", "book_detail", "progress_percent", "position", "updated_at")
        read_only_fields = ("updated_at",)

class BookmarkSerializer(PublishedBookSerializerMixin, serializers.ModelSerializer):
    class Meta:
        model = Bookmark
        fields = ("id", "book", "position", "label", "created_at")
        read_only_fields = ("created_at",)

class NoteSerializer(PublishedBookSerializerMixin, serializers.ModelSerializer):
    class Meta:
        model = Note
        fields = ("id", "book", "position", "content", "created_at", "updated_at")
        read_only_fields = ("created_at", "updated_at")

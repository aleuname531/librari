from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from rest_framework_simplejwt.tokens import RefreshToken
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from .models import Author, Book, Category, Favorite, ReadingProgress, UserLibrary

class CatalogApiTests(APITestCase):
    def setUp(self):
        self.author = Author.objects.create(name="Autore Test")
        self.category = Category.objects.create(name="Romanzo", slug="roman")
        self.book = Book.objects.create(
            title="Libro Test",
            slug="libri-test",
            description="Descrizione",
            author=self.author,
            language="sq",
            format=Book.Format.EBOOK,
            is_featured=True,
            is_published=True,
        )
        self.book.categories.add(self.category)

    def test_public_user_can_list_books(self):
        response = self.client.get(reverse("book-list"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)

    def test_user_sees_only_own_library(self):
        user = User.objects.create_user(username="ema", password="password123")
        self.client.force_authenticate(user)
        response = self.client.post(reverse("my-library-list"), {"book": self.book.id})
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["book"], self.book.id)

    def test_catalog_filters_books_by_multiple_public_filters(self):
        response = self.client.get(
            reverse("book-list"),
            {"category": "roman", "language": "SQ", "format": "ebook", "featured": "true"},
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(response.data["results"][0]["slug"], "libri-test")

    def test_unpublished_books_are_hidden_from_catalog(self):
        Book.objects.create(
                title="Libro Privato",
            slug="libri-privat",
                description="Non pubblicato",
            author=self.author,
            is_published=False,
        )

        response = self.client.get(reverse("book-list"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)

    def test_progress_create_updates_existing_record(self):
        user = User.objects.create_user(username="reader", password="password123")
        self.client.force_authenticate(user)

        first_response = self.client.post(
            reverse("progress-list"),
            {"book": self.book.id, "progress_percent": "25.00", "position": 10},
        )
        second_response = self.client.post(
            reverse("progress-list"),
            {"book": self.book.id, "progress_percent": "75.00", "position": 30},
        )

        self.assertEqual(first_response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(second_response.status_code, status.HTTP_200_OK)
        self.assertEqual(ReadingProgress.objects.filter(user=user, book=self.book).count(), 1)
        self.assertEqual(second_response.data["progress_percent"], "75.00")

    def test_progress_response_includes_book_details(self):
        user = User.objects.create_user(username="reader", password="password123")
        self.client.force_authenticate(user)
        self.client.post(
            reverse("progress-list"),
            {"book": self.book.id, "progress_percent": "50.00", "position": 20},
        )

        response = self.client.get(reverse("progress-list"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["results"][0]["book_detail"]["title"], self.book.title)

    def test_user_cannot_save_unpublished_book(self):
        draft = Book.objects.create(
                title="Bozza Test",
            slug="draft-test",
                description="Non è pronto",
            author=self.author,
            is_published=False,
        )
        user = User.objects.create_user(username="reader", password="password123")
        self.client.force_authenticate(user)

        response = self.client.post(reverse("my-library-list"), {"book": draft.id})

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_user_cannot_save_same_book_twice(self):
        user = User.objects.create_user(username="reader", password="password123")
        self.client.force_authenticate(user)

        first_response = self.client.post(reverse("my-library-list"), {"book": self.book.id})
        second_response = self.client.post(reverse("my-library-list"), {"book": self.book.id})

        self.assertEqual(first_response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(second_response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_user_can_remove_book_from_own_library(self):
        user = User.objects.create_user(username="reader", password="password123")
        self.client.force_authenticate(user)
        create_response = self.client.post(reverse("my-library-list"), {"book": self.book.id})

        delete_response = self.client.delete(
            reverse("my-library-detail", args=[create_response.data["id"]])
        )

        self.assertEqual(delete_response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(UserLibrary.objects.filter(user=user, book=self.book).exists())

    def test_user_can_add_and_remove_favorite(self):
        user = User.objects.create_user(username="favorite-user", password="password123")
        self.client.force_authenticate(user)

        create_response = self.client.post(reverse("favorite-list"), {"book": self.book.id})
        list_response = self.client.get(reverse("favorite-list"))
        delete_response = self.client.delete(reverse("favorite-detail", args=[create_response.data["id"]]))

        self.assertEqual(create_response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(list_response.data["results"][0]["book_detail"]["title"], self.book.title)
        self.assertEqual(delete_response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Favorite.objects.filter(user=user, book=self.book).exists())

    def test_user_cannot_see_another_users_favorites(self):
        first_user = User.objects.create_user(username="first-favorite", password="password123")
        second_user = User.objects.create_user(username="second-favorite", password="password123")
        Favorite.objects.create(user=first_user, book=self.book)
        self.client.force_authenticate(second_user)

        response = self.client.get(reverse("favorite-list"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 0)

    def test_user_sees_only_own_library_items(self):
        first_user = User.objects.create_user(username="first", password="password123")
        second_user = User.objects.create_user(username="second", password="password123")
        UserLibrary.objects.create(user=first_user, book=self.book)
        self.client.force_authenticate(second_user)

        response = self.client.get(reverse("my-library-list"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 0)

    def test_user_cannot_delete_another_users_library_item(self):
        first_user = User.objects.create_user(username="first", password="password123")
        second_user = User.objects.create_user(username="second", password="password123")
        library_item = UserLibrary.objects.create(user=first_user, book=self.book)
        self.client.force_authenticate(second_user)

        response = self.client.delete(reverse("my-library-detail", args=[library_item.id]))

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertTrue(UserLibrary.objects.filter(pk=library_item.id).exists())

    def test_staff_can_create_book_through_api(self):
        admin = User.objects.create_user(username="admin", password="password123", is_staff=True)
        self.client.force_authenticate(admin)
        ebook = SimpleUploadedFile("book.pdf", b"%PDF-1.4", content_type="application/pdf")

        response = self.client.post(
            reverse("book-list"),
            {
                "title": "Libër i ri",
                "slug": "liber-i-ri",
                "description": "Descrizione",
                "author": self.author.id,
                "categories": [self.category.id],
                "format": "ebook",
                "ebook_file": ebook,
                "is_published": True,
            },
            format="multipart",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["author"], self.author.id)
        self.assertTrue(Book.objects.filter(slug="liber-i-ri", is_published=True).exists())

    def test_regular_user_cannot_create_book_through_api(self):
        user = User.objects.create_user(username="reader", password="password123")
        self.client.force_authenticate(user)

        response = self.client.post(reverse("book-list"), {"title": "Non consentito"})

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_admin_upload_must_match_file_signature(self):
        admin = User.objects.create_user(username="admin", password="password123", is_staff=True)
        self.client.force_authenticate(admin)
        fake_pdf = SimpleUploadedFile("fake.pdf", b"not a pdf", content_type="application/pdf")

        response = self.client.post(
            reverse("book-list"),
            {
                "title": "Skedar i pavlefshëm",
                "slug": "skedar-i-pavlefshem",
                "description": "Descrizione",
                "author": self.author.id,
                "format": "ebook",
                "ebook_file": fake_pdf,
            },
            format="multipart",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("ebook_file", response.data)

    def test_logout_blacklists_refresh_token(self):
        user = User.objects.create_user(username="logout-user", password="password123")
        self.client.force_authenticate(user)
        refresh = str(RefreshToken.for_user(user))

        response = self.client.post(reverse("logout"), {"refresh": refresh})
        refresh_response = self.client.post(reverse("token_refresh"), {"refresh": refresh})

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(refresh_response.status_code, status.HTTP_401_UNAUTHORIZED)

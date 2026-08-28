from django.core.management.base import BaseCommand
from catalog.models import Author, Book, Category


class Command(BaseCommand):
    help = "Krijon autorë, kategori dhe libra demo për zhvillim lokal."

    def handle(self, *args, **options):
        categories = {
            slug: Category.objects.update_or_create(
                slug=slug,
                defaults={"name": name},
            )[0]
            for slug, name in {
                "roman": "Roman",
                "klasik": "Klasik",
                "zhvillim": "Zhvillim personal",
                "shkence": "Shkencë",
                "femije": "Për fëmijë",
            }.items()
        }

        authors = {
            key: Author.objects.update_or_create(name=name, defaults={"biography": biography})[0]
            for key, name, biography in [
                ("antoine", "Antoine de Saint-Exupéry", "Shkrimtar dhe aviator francez."),
                ("virginia", "Virginia Woolf", "Shkrimtare angleze e modernizmit."),
                ("james", "James Clear", "Autor dhe folës mbi zakonet dhe përmirësimin personal."),
                ("carl", "Carl Sagan", "Astronom dhe komunikues i njohur i shkencës."),
            ]
        }

        books = [
            {
                "title": "Princi i Vogël",
                "slug": "princi-i-vogel",
                "description": "Një udhëtim i paharrueshëm mbi miqësinë, dashurinë dhe atë që ka vërtet rëndësi.",
                "author": authors["antoine"],
                "language": "sq",
                "format": Book.Format.EBOOK,
                "is_featured": True,
                "categories": ["roman", "klasik", "femije"],
            },
            {
                "title": "Zakone Atomike",
                "slug": "zakone-atomike",
                "description": "Një mënyrë praktike për të ndërtuar zakone të mira dhe për të ndryshuar gradualisht jetën e përditshme.",
                "author": authors["james"],
                "language": "sq",
                "format": Book.Format.BOTH,
                "is_featured": True,
                "categories": ["zhvillim"],
            },
            {
                "title": "Dhoma e Zotit",
                "slug": "dhoma-e-zotit",
                "description": "Një roman i shkurtër mbi vetminë, identitetin dhe botën e brendshme të njeriut.",
                "author": authors["virginia"],
                "language": "en",
                "format": Book.Format.EBOOK,
                "is_featured": False,
                "categories": ["roman", "klasik"],
            },
            {
                "title": "Kozmos",
                "slug": "kozmos",
                "description": "Një eksplorim magjepsës i universit, historisë së shkencës dhe vendit tonë në të.",
                "author": authors["carl"],
                "language": "sq",
                "format": Book.Format.AUDIOBOOK,
                "is_featured": False,
                "categories": ["shkence"],
            },
            {
                "title": "Qyteti i Diellit",
                "slug": "qyteti-i-diellit",
                "description": "Një histori italiane mbi dijen, shoqërinë dhe ëndrrën për një botë më të mirë.",
                "author": authors["carl"],
                "language": "it",
                "format": Book.Format.EBOOK,
                "is_featured": False,
                "categories": ["klasik"],
            },
            {
                "title": "Hija e Erës",
                "slug": "hija-e-eres",
                "description": "Një mister spanjoll mes librave, kujtimeve dhe rrugëve të Barcelonës.",
                "author": authors["virginia"],
                "language": "es",
                "format": Book.Format.BOTH,
                "is_featured": True,
                "categories": ["roman"],
            },
        ]

        for book_data in books:
            category_slugs = book_data.pop("categories")
            book, created = Book.objects.update_or_create(
                slug=book_data["slug"],
                defaults={**book_data, "is_published": True},
            )
            book.categories.set([categories[slug] for slug in category_slugs])
            action = "Krijuar" if created else "Përditësuar"
            self.stdout.write(f"{action}: {book.title}")

        self.stdout.write(self.style.SUCCESS("Të dhënat demo u përgatitën me sukses."))

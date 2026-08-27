from django.core.management.base import BaseCommand
from catalog.models import Author, Book, Category


class Command(BaseCommand):
    help = "Crea autori, categorie e libri demo per lo sviluppo locale."

    def handle(self, *args, **options):
        categories = {
            slug: Category.objects.update_or_create(
                slug=slug,
                defaults={"name": name},
            )[0]
            for slug, name in {
                "roman": "Romanzo",
                "klasik": "Classici",
                "zhvillim": "Crescita personale",
                "shkence": "Scienza",
                "femije": "Per bambini",
            }.items()
        }

        authors = {
            key: Author.objects.get_or_create(name=name, defaults={"biography": biography})[0]
            for key, name, biography in [
                ("antoine", "Antoine de Saint-Exupéry", "Scrittore e aviatore francese."),
                ("virginia", "Virginia Woolf", "Scrittrice inglese del modernismo."),
                ("james", "James Clear", "Autore e divulgatore di abitudini e crescita personale."),
                ("carl", "Carl Sagan", "Astronomo e noto divulgatore scientifico."),
            ]
        }

        books = [
            {
                "title": "Princi i Vogël",
                "slug": "princi-i-vogel",
                "description": "Un viaggio indimenticabile sull'amicizia, sull'amore e su ciò che conta davvero.",
                "author": authors["antoine"],
                "language": "sq",
                "format": Book.Format.EBOOK,
                "is_featured": True,
                "categories": ["roman", "klasik", "femije"],
            },
            {
                "title": "Zakone Atomike",
                "slug": "zakone-atomike",
                "description": "Un metodo pratico per costruire buone abitudini e cambiare gradualmente la vita quotidiana.",
                "author": authors["james"],
                "language": "sq",
                "format": Book.Format.BOTH,
                "is_featured": True,
                "categories": ["zhvillim"],
            },
            {
                "title": "Dhoma e Zotit",
                "slug": "dhoma-e-zotit",
                "description": "Un breve romanzo sulla solitudine, sull'identità e sul mondo interiore dell'essere umano.",
                "author": authors["virginia"],
                "language": "en",
                "format": Book.Format.EBOOK,
                "is_featured": False,
                "categories": ["roman", "klasik"],
            },
            {
                "title": "Kozmos",
                "slug": "kozmos",
                "description": "Un'affascinante esplorazione dell'universo, della storia della scienza e del nostro posto al suo interno.",
                "author": authors["carl"],
                "language": "sq",
                "format": Book.Format.AUDIOBOOK,
                "is_featured": False,
                "categories": ["shkence"],
            },
            {
                "title": "Qyteti i Diellit",
                "slug": "qyteti-i-diellit",
                "description": "Una storia italiana sul sapere, sulla società e sul sogno di un mondo migliore.",
                "author": authors["carl"],
                "language": "it",
                "format": Book.Format.EBOOK,
                "is_featured": False,
                "categories": ["klasik"],
            },
            {
                "title": "Hija e Erës",
                "slug": "hija-e-eres",
                "description": "Un mistero spagnolo tra libri, ricordi e le strade di Barcellona.",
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
            action = "Creato" if created else "Aggiornato"
            self.stdout.write(f"{action}: {book.title}")

        self.stdout.write(self.style.SUCCESS("I dati demo sono stati preparati con successo."))

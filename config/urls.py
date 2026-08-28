from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.http import FileResponse
from django.urls import include, path, re_path
from django.views.static import serve
from pathlib import Path
from rest_framework_simplejwt.views import TokenRefreshView
from accounts.views import LoginView, LogoutView

FRONTEND_ROOT = Path(settings.BASE_DIR) / "frontend"


def serve_frontend_file(request, filename):
    return FileResponse(open(FRONTEND_ROOT / filename, "rb"), content_type="text/html")

urlpatterns = [
    path("", lambda request: serve_frontend_file(request, "index.html"), name="frontend-index"),
    path("library.html", lambda request: serve_frontend_file(request, "library.html"), name="frontend-library"),
    path("reading.html", lambda request: serve_frontend_file(request, "reading.html"), name="frontend-reading"),
    path("favorites.html", lambda request: serve_frontend_file(request, "favorites.html"), name="frontend-favorites"),
    re_path(r"^(?P<path>app\.js|account\.js|styles\.css)$", lambda request, path: serve(request, path, document_root=FRONTEND_ROOT)),
    path("admin/", admin.site.urls),
    path("api/auth/register/", include("accounts.urls")),
    path("api/auth/token/", LoginView.as_view(), name="token_obtain_pair"),
    path("api/auth/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("api/auth/logout/", LogoutView.as_view(), name="logout"),
    path("api/", include("catalog.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

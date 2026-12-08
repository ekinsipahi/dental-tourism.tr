from django.urls import path
from django.views.generic import RedirectView

from . import package_views as views

app_name = "origins"
urlpatterns = [
    # 9.12.2026: köken listesi sayfası yok; /dental-holidays-from/ (her dilde) 404 veriyordu → paketler sayfası
    path("", RedirectView.as_view(pattern_name="packages:index", permanent=True), name="index"),
    path("<slug:country>/", views.package_origin, name="detail"),
]

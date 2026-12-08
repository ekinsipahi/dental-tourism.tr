from django.urls import path
from django.views.generic import RedirectView

from . import views

app_name = "doctors"
urlpatterns = [
    # 9.12.2026: hekim listesi sayfası yok; /dentists/ (her dilde) 404 veriyordu → klinik listesi (hekimler kliniklerin içinde)
    path("", RedirectView.as_view(pattern_name="clinics:list", permanent=True), name="index"),
    path("<slug:slug>/", views.doctor_detail, name="detail"),
]

from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/api/", include("accounts.urls")),
    path("graph/api/", include("neuromap.urls")),
]

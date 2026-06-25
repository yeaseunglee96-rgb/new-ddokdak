from django.urls import path

from . import views


app_name = "commodity"

urlpatterns = [
    path("api/prices/", views.commodity_prices, name="prices"),
    path("api/crypto/", views.crypto_prices, name="crypto"),
    path("api/realestate/", views.realestate_prices, name="realestate"),
]

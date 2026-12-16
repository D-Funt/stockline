from django.urls import path

from inventory import views
from stockline import health

urlpatterns = [
    path("health/live", health.live, name="health-live"),
    path("health/ready", health.ready, name="health-ready"),
    path("products", views.ProductListCreate.as_view(), name="products"),
    path("stock", views.StockListCreate.as_view(), name="stock"),
]

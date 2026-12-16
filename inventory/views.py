from rest_framework import generics

from inventory.models import Product, Stock
from inventory.serializers import ProductSerializer, StockSerializer


class ProductListCreate(generics.ListCreateAPIView):
    """GET /products lista los productos; POST /products crea uno."""

    queryset = Product.objects.all()
    serializer_class = ProductSerializer


class StockListCreate(generics.ListCreateAPIView):
    """GET /stock lista el stock; POST /stock registra el de un producto."""

    queryset = Stock.objects.all()
    serializer_class = StockSerializer

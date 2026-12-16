from rest_framework import serializers

from inventory.models import Product, Stock


class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = ["id", "sku", "name", "created_at"]
        read_only_fields = ["id", "created_at"]


class StockSerializer(serializers.ModelSerializer):
    class Meta:
        model = Stock
        fields = ["id", "product", "quantity", "updated_at"]
        read_only_fields = ["id", "updated_at"]

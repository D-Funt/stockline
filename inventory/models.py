from django.db import models


class Product(models.Model):
    """Un artículo del catálogo, identificado por su SKU."""

    sku = models.CharField(max_length=64, unique=True)
    name = models.CharField(max_length=200)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return f"{self.sku} ({self.name})"


class Stock(models.Model):
    """Unidades disponibles de un producto. Un producto tiene un único registro de stock."""

    product = models.OneToOneField(Product, on_delete=models.CASCADE, related_name="stock")
    quantity = models.PositiveIntegerField()
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return f"{self.product.sku}: {self.quantity}"

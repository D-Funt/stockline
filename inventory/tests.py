from django.test import TestCase

from inventory.models import Product, Stock


class ProductApiTests(TestCase):
    def test_create_and_list_products(self):
        response = self.client.post(
            "/products", {"sku": "TSHIRT-M", "name": "Camiseta M"}, content_type="application/json"
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["sku"], "TSHIRT-M")

        response = self.client.get("/products")
        self.assertEqual(response.status_code, 200)
        body = response.json()
        self.assertEqual(body["count"], 1)
        self.assertEqual(body["results"][0]["name"], "Camiseta M")

    def test_duplicate_sku_is_rejected(self):
        Product.objects.create(sku="TSHIRT-M", name="Camiseta M")
        response = self.client.post(
            "/products", {"sku": "TSHIRT-M", "name": "Otra"}, content_type="application/json"
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("sku", response.json())

    def test_missing_fields_are_rejected(self):
        response = self.client.post("/products", {}, content_type="application/json")
        self.assertEqual(response.status_code, 400)
        self.assertEqual(set(response.json()), {"sku", "name"})

    def test_other_methods_are_not_allowed(self):
        self.assertEqual(self.client.delete("/products").status_code, 405)


class StockApiTests(TestCase):
    def setUp(self):
        self.product = Product.objects.create(sku="TSHIRT-M", name="Camiseta M")

    def test_create_and_list_stock(self):
        response = self.client.post(
            "/stock", {"product": self.product.id, "quantity": 12}, content_type="application/json"
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["quantity"], 12)

        response = self.client.get("/stock")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["results"][0]["product"], self.product.id)

    def test_negative_quantity_is_rejected(self):
        response = self.client.post(
            "/stock", {"product": self.product.id, "quantity": -1}, content_type="application/json"
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("quantity", response.json())

    def test_unknown_product_is_rejected(self):
        response = self.client.post(
            "/stock", {"product": 999999, "quantity": 1}, content_type="application/json"
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("product", response.json())

    def test_second_stock_for_same_product_is_rejected(self):
        Stock.objects.create(product=self.product, quantity=5)
        response = self.client.post(
            "/stock", {"product": self.product.id, "quantity": 3}, content_type="application/json"
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("product", response.json())

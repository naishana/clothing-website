from django.contrib.auth.models import User
from django.db import models


class UserProfile(models.Model):
    ROLE_CHOICES = (
        ('customer', 'Customer'),
        ('seller', 'Seller'),
    )
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES)

    def __str__(self):
        return f"{self.user.username} ({self.role})"


class Customer(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    address = models.TextField(blank=True)
    phone = models.CharField(max_length=15, blank=True)

    def __str__(self):
        return self.user.username


class Seller(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    shop_name = models.CharField(max_length=150)
    shop_address = models.TextField()
    gst_number = models.CharField(max_length=20, blank=True)

    def __str__(self):
        return self.shop_name


class Product(models.Model):
    seller = models.ForeignKey(Seller, on_delete=models.CASCADE)
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    image = models.ImageField(upload_to='product_images/', blank=True, null=True)
    stock = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    # ✅ Category booleans
    is_shopformen = models.BooleanField(default=False)
    is_shopforwomen = models.BooleanField(default=False)
    is_shopforoffer = models.BooleanField(default=False)

    def __str__(self):
        return self.name

class CartItem(models.Model):
    """
    One row per (user, product) pair.  No separate Cart model needed.
    """
    user     = models.ForeignKey(User, on_delete=models.CASCADE,
                                 related_name="cart_items")
    product  = models.ForeignKey(Product, on_delete=models.CASCADE,
                                 related_name="cart_items")
    quantity = models.PositiveIntegerField(default=1)

    class Meta:
        unique_together = ("user", "product")   # prevents duplicate rows

    def subtotal(self):
        return self.quantity * self.product.price

    def __str__(self) -> str:                  # ← double underscores!
        return f"{self.user} — {self.product.name} — {self.quantity}"
from django.db import models
from decimal import Decimal


class Table(models.Model):
    number = models.PositiveIntegerField(unique=True)
    status = models.CharField(
        max_length=20,
        choices=[('available', 'Available'), ('occupied', 'Occupied')],
        default='available'
    )

    def __str__(self):
        return f"Table {self.number}"


class MenuCategory(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name


class MenuItem(models.Model):
    name = models.CharField(max_length=100)
    category = models.ForeignKey(MenuCategory, on_delete=models.CASCADE, related_name='items')
    price = models.DecimalField(max_digits=8, decimal_places=2)
    available = models.BooleanField(default=True)

    def __str__(self):
        return self.name


class Order(models.Model):
    table = models.ForeignKey(Table, on_delete=models.CASCADE, related_name='orders')
    status = models.CharField(
        max_length=20,
        choices=[('active', 'Active'), ('completed', 'Completed')],
        default='active'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def subtotal(self):
        return sum((item.subtotal() for item in self.items.all()), Decimal('0.00'))

    def tax(self):
        return (self.subtotal() * Decimal('0.05')).quantize(Decimal('0.01'))

    def total(self):
        return (self.subtotal() + self.tax()).quantize(Decimal('0.01'))

    def __str__(self):
        return f"Order #{self.id} (Table {self.table.number})"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    menu_item = models.ForeignKey(MenuItem, on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField(default=1)
    price = models.DecimalField(max_digits=8, decimal_places=2)

    def subtotal(self):
        return (self.price * self.quantity).quantize(Decimal('0.01'))

    def __str__(self):
        return f"{self.menu_item.name} x {self.quantity}"


class Payment(models.Model):
    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name='payment')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_method = models.CharField(
        max_length=20,
        choices=[('cash', 'Cash'), ('card', 'Card')]
    )
    paid_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Payment for Order #{self.order.id} - ₹{self.amount}"

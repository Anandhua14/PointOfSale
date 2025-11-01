from rest_framework import serializers
from .models import Table, MenuCategory, MenuItem, Order, OrderItem, Payment


class TableSerializer(serializers.ModelSerializer):
    class Meta:
        model = Table
        fields = ['id', 'number', 'status']


class MenuItemSerializer(serializers.ModelSerializer):
    category = serializers.CharField(source='category.name')

    class Meta:
        model = MenuItem
        fields = ['id', 'name', 'category', 'price', 'available']


class MenuCategoryWithItemsSerializer(serializers.ModelSerializer):
    items = MenuItemSerializer(many=True)

    class Meta:
        model = MenuCategory
        fields = ['id', 'name', 'items']


class OrderItemSerializer(serializers.ModelSerializer):
    menu_item_name = serializers.CharField(source='menu_item.name', read_only=True)

    class Meta:
        model = OrderItem
        fields = ['id', 'menu_item', 'menu_item_name', 'quantity', 'price']


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    subtotal = serializers.SerializerMethodField()
    tax = serializers.SerializerMethodField()
    total = serializers.SerializerMethodField()

    class Meta:
        model = Order
        fields = ['id', 'table', 'status', 'created_at', 'items', 'subtotal', 'tax', 'total']

    def get_subtotal(self, obj):
        return str(obj.subtotal())

    def get_tax(self, obj):
        return str(obj.tax())

    def get_total(self, obj):
        return str(obj.total())


class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = ['id', 'order', 'amount', 'payment_method', 'paid_at']



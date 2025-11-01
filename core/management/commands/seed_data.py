from decimal import Decimal
from django.core.management.base import BaseCommand
from core.models import Table, MenuCategory, MenuItem


class Command(BaseCommand):
    help = 'Seed database with sample tables and menu items'

    def handle(self, *args, **options):
        # Create tables
        tables_created = 0
        for i in range(1, 13):
            table, created = Table.objects.get_or_create(number=i, defaults={'status': 'available'})
            if created:
                tables_created += 1
        self.stdout.write(self.style.SUCCESS(f'Created {tables_created} tables'))

        # Create menu categories and items
        categories_data = {
            'Appetizers': [
                {'name': 'Garlic Bread', 'price': Decimal('4.99')},
                {'name': 'Caesar Salad', 'price': Decimal('8.99')},
                {'name': 'Mozzarella Sticks', 'price': Decimal('6.99')},
            ],
            'Main Courses': [
                {'name': 'Margherita Pizza', 'price': Decimal('12.99')},
                {'name': 'Pepperoni Pizza', 'price': Decimal('14.99')},
                {'name': 'Grilled Chicken Breast', 'price': Decimal('16.99')},
                {'name': 'Fish & Chips', 'price': Decimal('13.99')},
                {'name': 'Beef Burger', 'price': Decimal('11.99')},
            ],
            'Desserts': [
                {'name': 'Chocolate Cake', 'price': Decimal('6.99')},
                {'name': 'Ice Cream Sundae', 'price': Decimal('5.99')},
                {'name': 'Cheesecake', 'price': Decimal('7.99')},
            ],
            'Beverages': [
                {'name': 'Coca Cola', 'price': Decimal('2.99')},
                {'name': 'Orange Juice', 'price': Decimal('3.49')},
                {'name': 'Coffee', 'price': Decimal('2.49')},
                {'name': 'Beer', 'price': Decimal('4.99')},
            ],
        }

        items_created = 0
        for cat_name, items in categories_data.items():
            category, _ = MenuCategory.objects.get_or_create(name=cat_name)
            for item_data in items:
                item, created = MenuItem.objects.get_or_create(
                    name=item_data['name'],
                    defaults={'category': category, 'price': item_data['price'], 'available': True}
                )
                if created:
                    items_created += 1

        self.stdout.write(self.style.SUCCESS(f'Created {items_created} menu items'))
        self.stdout.write(self.style.SUCCESS('Seed data created successfully!'))


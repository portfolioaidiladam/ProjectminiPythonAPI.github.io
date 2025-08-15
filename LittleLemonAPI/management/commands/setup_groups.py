# Create a management command to setup initial data
# LittleLemonAPI/management/commands/setup_groups.py

from LittleLemonAPI.models import Category, MenuItem
from django.contrib.auth.models import Group, User
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = 'Create user groups and sample data'

    def handle(self, *args, **kwargs):
        # Create groups
        manager_group, _ = Group.objects.get_or_create(name='Manager')
        delivery_group, _ = Group.objects.get_or_create(name='Delivery crew')
        
        # Create superuser
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin', 'admin@littlelemon.com', 'admin123')
            self.stdout.write(self.style.SUCCESS('Superuser created: admin/admin123'))
        
        # Create sample users
        users_data = [
            {'username': 'manager1', 'password': 'manager123', 'group': manager_group},
            {'username': 'manager2', 'password': 'manager123', 'group': manager_group},
            {'username': 'delivery1', 'password': 'delivery123', 'group': delivery_group},
            {'username': 'delivery2', 'password': 'delivery123', 'group': delivery_group},
            {'username': 'customer1', 'password': 'customer123', 'group': None},
            {'username': 'customer2', 'password': 'customer123', 'group': None},
        ]
        
        for user_data in users_data:
            if not User.objects.filter(username=user_data['username']).exists():
                user = User.objects.create_user(
                    username=user_data['username'],
                    password=user_data['password'],
                    email=f"{user_data['username']}@littlelemon.com"
                )
                if user_data['group']:
                    user.groups.add(user_data['group'])
                self.stdout.write(self.style.SUCCESS(f"User created: {user_data['username']}"))
        
        # Create sample categories
        categories_data = [
            {'title': 'Appetizers', 'slug': 'appetizers'},
            {'title': 'Main Courses', 'slug': 'main-courses'},
            {'title': 'Desserts', 'slug': 'desserts'},
            {'title': 'Beverages', 'slug': 'beverages'},
        ]
        
        for cat_data in categories_data:
            category, created = Category.objects.get_or_create(
                slug=cat_data['slug'],
                defaults={'title': cat_data['title']}
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f"Category created: {cat_data['title']}"))
        
        # Create sample menu items
        menu_items_data = [
            {'title': 'Beef Pasta', 'price': 12.00, 'category': 'main-courses', 'featured': True},
            {'title': 'Tomato Pasta', 'price': 5.00, 'category': 'main-courses', 'featured': False},
            {'title': 'Greek Salad', 'price': 7.00, 'category': 'appetizers', 'featured': False},
            {'title': 'Bruschetta', 'price': 5.50, 'category': 'appetizers', 'featured': False},
            {'title': 'Lemon Cake', 'price': 6.00, 'category': 'desserts', 'featured': False},
            {'title': 'Ice Cream', 'price': 4.00, 'category': 'desserts', 'featured': False},
            {'title': 'Lemonade', 'price': 3.00, 'category': 'beverages', 'featured': False},
            {'title': 'Orange Juice', 'price': 3.50, 'category': 'beverages', 'featured': False},
        ]
        
        for item_data in menu_items_data:
            category = Category.objects.get(slug=item_data['category'])
            menu_item, created = MenuItem.objects.get_or_create(
                title=item_data['title'],
                defaults={
                    'price': item_data['price'],
                    'category': category,
                    'featured': item_data['featured']
                }
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f"Menu item created: {item_data['title']}"))
        
        self.stdout.write(self.style.SUCCESS('Setup completed!'))
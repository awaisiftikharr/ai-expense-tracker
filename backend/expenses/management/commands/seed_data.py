from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from expenses.models import Category, BudgetLimit, Transaction
from decimal import Decimal

User = get_user_model()


class Command(BaseCommand):
    help = "Seed the database with demo categories, budgets, and transactions"

    def handle(self, *args, **options):
        user, _ = User.objects.get_or_create(username="demo", defaults={"email": "demo@example.com"})
        if not user.check_password("demo12345"):
            user.set_password("demo12345")
            user.save()

        categories = [
            ("Food & Dining", "Meals and restaurants"),
            ("Transportation", "Taxi, fuel, transit"),
            ("Shopping", "Retail purchases"),
            ("Bills & Utilities", "Utility and service payments"),
            ("Health & Wellness", "Medical and wellness"),
            ("Business Expense", "Client and work expenses"),
            ("Entertainment", "Movies and leisure"),
            ("Travel", "Flights and hotels"),
        ]
        for name, description in categories:
            Category.objects.get_or_create(name=name, defaults={"description": description})

        for category_name in ["Food & Dining", "Transportation", "Bills & Utilities"]:
            category = Category.objects.get(name=category_name)
            BudgetLimit.objects.get_or_create(user=user, category=category, defaults={"monthly_limit": Decimal("1000")})

        if not Transaction.objects.filter(user=user).exists():
            Transaction.objects.create(user=user, description="Client dinner at a premium restaurant", amount=Decimal("1500"), category=Category.objects.get(name="Business Expense"), source="seed")
            Transaction.objects.create(user=user, description="Uber ride to meeting", amount=Decimal("350"), category=Category.objects.get(name="Transportation"), source="seed")
            Transaction.objects.create(user=user, description="Electricity bill", amount=Decimal("2200"), category=Category.objects.get(name="Bills & Utilities"), source="seed")
        self.stdout.write(self.style.SUCCESS("Demo data seeded successfully"))

from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import AIInsight, BudgetLimit, Category, Transaction

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("id", "username", "email")


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = "__all__"


class BudgetLimitSerializer(serializers.ModelSerializer):
    class Meta:
        model = BudgetLimit
        fields = "__all__"


class TransactionSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", read_only=True)

    class Meta:
        model = Transaction
        fields = ("id", "description", "amount", "category", "category_name", "transaction_date", "source", "ai_confidence", "created_at")


class AIInsightSerializer(serializers.ModelSerializer):
    class Meta:
        model = AIInsight
        fields = "__all__"


class ExpenseInputSerializer(serializers.Serializer):
    text = serializers.CharField(required=True, trim_whitespace=True)

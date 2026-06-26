from __future__ import annotations

import logging
from decimal import Decimal
from typing import Any

from django.contrib.auth import get_user_model
from django.db.models import Sum
from rest_framework import status, viewsets
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from .ai_service import generate_financial_insight
from .ml_utils import classify_expense
from .models import AIInsight, BudgetLimit, Category, Transaction
from .serializers import (
    AIInsightSerializer,
    BudgetLimitSerializer,
    CategorySerializer,
    ExpenseInputSerializer,
    TransactionSerializer,
    UserSerializer,
)

logger = logging.getLogger(__name__)
User = get_user_model()


class UserViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]


class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [IsAuthenticated]


class BudgetLimitViewSet(viewsets.ModelViewSet):
    queryset = BudgetLimit.objects.all()
    serializer_class = BudgetLimitSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return BudgetLimit.objects.filter(user=self.request.user)


class TransactionViewSet(viewsets.ModelViewSet):
    queryset = Transaction.objects.all()
    serializer_class = TransactionSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Transaction.objects.filter(user=self.request.user).select_related("category")

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class AIInsightViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = AIInsight.objects.all()
    serializer_class = AIInsightSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return AIInsight.objects.filter(user=self.request.user)


class CustomTokenObtainPairView(TokenObtainPairView):
    permission_classes = [AllowAny]


class CustomTokenRefreshView(TokenRefreshView):
    permission_classes = [AllowAny]


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def parse_expense(request: Any) -> Response:
    serializer = ExpenseInputSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    try:
        result = classify_expense(serializer.validated_data["text"])
    except ValueError as exc:
        logger.warning("Expense parsing failed: %s", exc)
        return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)

    return Response(result)


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def create_transaction_from_text(request: Any) -> Response:
    serializer = ExpenseInputSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    try:
        result = classify_expense(serializer.validated_data["text"])
    except ValueError as exc:
        logger.warning("Expense parsing failed: %s", exc)
        return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)

    category, created = Category.objects.get_or_create(name=result["category"])
    transaction = Transaction.objects.create(
        user=request.user,
        description=serializer.validated_data["text"],
        amount=Decimal(str(result["amount"])),
        category=category,
        source="ai_parser",
        ai_confidence=result["confidence"],
    )
    return Response(TransactionSerializer(transaction).data, status=status.HTTP_201_CREATED)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def analytics_summary(request: Any) -> Response:
    transactions = Transaction.objects.filter(user=request.user)
    total_spend = transactions.aggregate(total=Sum("amount"))["total"] or Decimal("0")
    by_category = (
        transactions.values("category__name")
        .annotate(total=Sum("amount"))
        .order_by("-total")
    )
    insight = generate_financial_insight(float(total_spend), list(by_category))
    return Response({"total_spend": total_spend, "by_category": list(by_category), "insights": [insight]})

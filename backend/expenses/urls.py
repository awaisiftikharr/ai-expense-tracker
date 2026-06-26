from django.urls import path
from .views import (
    AIInsightViewSet,
    BudgetLimitViewSet,
    CategoryViewSet,
    CustomTokenObtainPairView,
    CustomTokenRefreshView,
    TransactionViewSet,
    analytics_summary,
    create_transaction_from_text,
    parse_expense,
)

urlpatterns = [
    path("auth/login/", CustomTokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("auth/refresh/", CustomTokenRefreshView.as_view(), name="token_refresh"),
    path("categories/", CategoryViewSet.as_view({"get": "list", "post": "create"}), name="category-list"),
    path("budgets/", BudgetLimitViewSet.as_view({"get": "list", "post": "create"}), name="budget-list"),
    path("transactions/", TransactionViewSet.as_view({"get": "list", "post": "create"}), name="transaction-list"),
    path("insights/", AIInsightViewSet.as_view({"get": "list"}), name="insight-list"),
    path("parse-expense/", parse_expense, name="parse-expense"),
    path("create-from-text/", create_transaction_from_text, name="create-from-text"),
    path("analytics/", analytics_summary, name="analytics"),
]

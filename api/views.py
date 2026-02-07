from django.db.models import Count, DecimalField, ExpressionWrapper, F, Sum
from django.db.models.functions import TruncMonth
from rest_framework import permissions, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response
from rest_framework.generics import CreateAPIView

from api.models import Category, Order, OrderItem, Product, Review
from api.permissions import IsAdminOrReadOnly, IsOwnerOrAdmin
from api.serializers import (
    CategorySerializer,
    OrderItemSerializer,
    OrderSerializer,
    ProductSerializer,
    ReviewSerializer,
    UserRegistrationSerializer,
)


class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [IsAdminOrReadOnly]


class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    permission_classes = [IsAdminOrReadOnly]
    filterset_fields = ["category", "is_active"]
    search_fields = ["name", "sku"]
    ordering_fields = ["name", "price", "created_at"]

    @action(detail=False, methods=["get"], url_path="by-prefix")
    def by_prefix(self, request):
        prefix = request.query_params.get("prefix", "").strip()
        if not prefix:
            return Response(
                {"detail": "Query param 'prefix' is required."},
                status=400,
            )
        queryset = self.filter_queryset(
            self.get_queryset().filter(name__istartswith=prefix)
        )
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)


class OrderViewSet(viewsets.ModelViewSet):
    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticated]
    ordering_fields = ["created_at", "status"]

    def get_queryset(self):
        queryset = Order.objects.all().prefetch_related("items")
        if self.request.user.is_staff:
            return queryset
        return queryset.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=False, methods=["get"], url_path="my-orders")
    def my_orders(self, request):
        queryset = self.get_queryset().filter(user=request.user)
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    @action(
        detail=False,
        methods=["get"],
        url_path="monthly-summary",
        permission_classes=[permissions.IsAdminUser],
    )
    def monthly_summary(self, request):
        total_expr = ExpressionWrapper(
            F("items__price_at_purchase") * F("items__quantity"),
            output_field=DecimalField(max_digits=12, decimal_places=2),
        )
        data = (
            Order.objects.all()
            .annotate(month=TruncMonth("created_at"))
            .values("month")
            .annotate(
                orders_count=Count("id", distinct=True),
                revenue=Sum(total_expr),
            )
            .order_by("month")
        )
        return Response(list(data))


class OrderItemViewSet(viewsets.ModelViewSet):
    serializer_class = OrderItemSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        queryset = OrderItem.objects.select_related("order", "product")
        if self.request.user.is_staff:
            return queryset
        return queryset.filter(order__user=self.request.user)

    def perform_create(self, serializer):
        order = serializer.validated_data.get("order")
        if not self.request.user.is_staff and order.user_id != self.request.user.id:
            raise PermissionDenied("Cannot add items to another user's order.")
        serializer.save()


class ReviewViewSet(viewsets.ModelViewSet):
    queryset = Review.objects.all()
    serializer_class = ReviewSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrAdmin]
    filterset_fields = ["product", "rating"]
    ordering_fields = ["created_at", "rating"]

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class RegisterView(CreateAPIView):
    serializer_class = UserRegistrationSerializer
    permission_classes = [permissions.AllowAny]

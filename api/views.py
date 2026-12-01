from decimal import Decimal

from django.db.models import DecimalField, ExpressionWrapper, F, Sum
from django.http import JsonResponse
from rest_framework.generics import ListCreateAPIView

from .models import Person, Product
from .serializers import ProductSerializer


class ProductListCreateView(ListCreateAPIView):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer


def _decimal_string(value):
    return format(value.normalize(), "f")


def aggregate_balances(request):
    total_balance = Person.objects.aggregate(total=Sum("balance"))["total"]
    if total_balance is None:
        total_balance = Decimal("0")
    return JsonResponse({"total_balance": _decimal_string(total_balance)})


def people_with_total_money(request):
    people = Person.objects.annotate(
        total_money=ExpressionWrapper(
            F("salary") + F("balance"),
            output_field=DecimalField(max_digits=13, decimal_places=2),
        )
    ).values("name", "total_money")
    return JsonResponse(
        [
            {"name": person["name"], "total_money": _decimal_string(person["total_money"])}
            for person in people
        ],
        safe=False,
    )


def almaty_people(request):
    people_queryset = Person.objects.filter(city="Алматы")
    print("QuerySet создан")
    print(people_queryset.query)
    people = list(people_queryset)
    print("Запрос выполнен")
    return JsonResponse(
        [
            {
                "name": person.name,
                "salary": _decimal_string(person.salary),
                "balance": _decimal_string(person.balance),
                "city": person.city,
            }
            for person in people
        ],
        safe=False,
    )

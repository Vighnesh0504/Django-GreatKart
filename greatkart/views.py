from django.shortcuts import render
from store.models import *
def index(request):
    products = Product.objects.filter(is_available=True)

    return render(request, "index.html",context={"products":products})
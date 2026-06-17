from django.contrib import admin
from django.urls import path
from .views import *
from django.conf.urls.static import static
from django.conf import settings
urlpatterns = [
    path('add_cart/<int:product_id>/',add_cart,name='add_cart'),
    path('removeone/<int:product_id>/',removeone,name='removeone'),
    path('remove/<int:product_id>/',removeall,name='remove'),
    path('',cart,name='cart'),
    path('add_quantity/<int:cart_item_id>/',add_quantity, name='add_quantity'),
    path('checkout',checkout,name='checkout'),
]

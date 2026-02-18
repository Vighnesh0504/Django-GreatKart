from django.contrib import admin
from .models import Cart, CartItem
# Register your models here.

class CartAdmin(admin.ModelAdmin):
    list_display = ('cart_id', 'date_added')


class CartItemAdmin(admin.ModelAdmin):
    # Add 'get_variations' to the list_display
    list_display = ('product', 'get_variations', 'quantity')

    def get_variations(self, obj):
        # This joins all variations associated with this CartItem into a string
        return ", ".join([str(v.variation_value) for v in obj.variations.all()])

    # Optional: Give the column a nice name in the Admin UI
    get_variations.short_description = 'Variations'

admin.site.register(Cart, CartAdmin)
admin.site.register(CartItem, CartItemAdmin)
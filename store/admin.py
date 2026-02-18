from django.contrib import admin
from store.models import *

# Register your models here.
class ProductAdmin(admin.ModelAdmin):
    list_display = ('product_name','category','price','is_available','stock','modifies_date')
    prepopulated_fields={'slug':('product_name',)}
    search_fields = ['product_name']

class VariationAdmin(admin.ModelAdmin):
    list_display = ('product', 'variation_category', 'variation_value', 'is_active')
    list_editable = ('is_active',)
    list_filter = ('product', 'variation_category', 'variation_value')

admin.site.register(Product,ProductAdmin)
admin.site.register(Variation,VariationAdmin)
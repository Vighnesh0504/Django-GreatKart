from django.db import models

from store.models import *
from accounts.models import *

# Create your models here.
class Cart(models.Model):
    cart_id = models.CharField(max_length=200, primary_key=True)
    date_added=models.DateTimeField(auto_now_add=True)

class CartItem(models.Model):
    user=models.ForeignKey(Account,on_delete=models.CASCADE,null=True)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    variations = models.ManyToManyField(Variation, blank=True)
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE,null=True)
    quantity = models.IntegerField(default=1)

    def __unicode__(self):
        return self.product

    def subtotal(self):
        return self.product.price * self.quantity
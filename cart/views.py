from django.shortcuts import render,redirect

from cart.models import Cart,CartItem
from store.models import *


# Create your views def cart
def cart_id(request):
    cart = request.session.session_key
    if not cart:
        cart=request.session.create()
    return cart

def add_cart(request,product_id):
    product = Product.objects.get(id=product_id)
    try:
        cart = Cart.objects.get(cart_id=cart_id(request))
    except Cart.DoesNotExist:
        cart=Cart.objects.create(cart_id=cart_id(request))
    cart.save()

    try:
        product_variation=[]
        if request.method == 'POST':
            for item in request.POST:
                key=item
                value=request.POST[key]
                if key == 'csrfmiddlewaretoken':
                    continue
                try:
                    variation=Variation.objects.get(product=product,variation_category=key,variation_value=value)
                    product_variation.append(variation)
                except :
                    pass
        is_cart_item_exists=CartItem.objects.filter(cart=cart,product=product).exists()
        if is_cart_item_exists:
            cart_item=CartItem.objects.filter(cart=cart,product=product)
            id=[]
            ex_var_item=[]
            for item in cart_item:
                existing_variation=item.variations.all()
                ex_var_item.append(list(existing_variation))
                id.append(item.id)

            product_variation.sort(key=lambda x: x.id)  # Sort both lists by ID
            for items in ex_var_item:
                items.sort(key=lambda x: x.id)

            if product_variation in ex_var_item:
                index=ex_var_item.index(product_variation)
                item_id=id[index]
                item=CartItem.objects.get(product=product,id=item_id)
                item.quantity=item.quantity+1
                item.save()
            else:
                item=CartItem.objects.create(product=product,cart=cart,quantity=1)
                if len(product_variation)>0:
                    item.variations.clear()
                    item.variations.add(*product_variation)
                item.save()
        else:
            cart_item = CartItem.objects.create(
                product=product,
                quantity=1,
                cart=cart,
            )
            if len(product_variation) > 0:
                cart_item.variations.clear()
                cart_item.variations.add(*product_variation)
            cart_item.save()
    except:
        pass
    return redirect('cart')


# Change cart_item=None to cart_items=None to avoid confusion
def cart(request, total=0, quantity=0, cart_items=None):
    tax = 0
    grand_total = 0
    try:
        # FIX: Changed cart_item(request) to cart_id(request)
        cart = Cart.objects.get(cart_id=cart_id(request))
        cart_items = CartItem.objects.filter(cart=cart)

        for cart_item in cart_items:
            total += (cart_item.product.price * cart_item.quantity)
            quantity += cart_item.quantity

        tax = (2 * total) / 100
        grand_total = total + tax

    except Cart.DoesNotExist:
        pass

    context = {
        'total': total,
        'quantity': quantity,
        'cart_items': cart_items,
        'tax': tax,
        'grand_total': grand_total,
    }
    return render(request, 'cart.html', context)

def removeone(request,product_id):
    try:
        cart = Cart.objects.get(cart_id=cart_id(request))
        cart_item = CartItem.objects.get(id=product_id)
        if cart_item.quantity > 1:
            cart_item.quantity -= 1
            cart_item.save()
        else:
            cart_item.delete()
    except CartItem.DoesNotExist:
        pass
    return redirect('cart')

def removeall(request,product_id):
    try:
        cart = Cart.objects.get(cart_id=cart_id(request))
        cart_item = CartItem.objects.get(id=product_id)

        cart_item.delete()
    except CartItem.DoesNotExist:
        pass
    return redirect('cart')


def add_quantity(request, cart_item_id):
    cart_item = CartItem.objects.get(id=cart_item_id)
    # Optional: Check stock before incrementing
    if cart_item.product.stock > cart_item.quantity:
        cart_item.quantity += 1
        cart_item.save()
    return redirect('cart')

from django.shortcuts import render,redirect

from cart.models import Cart,CartItem
from store.models import *
from django.contrib.auth.decorators import login_required

# Create your views def cart
def cart_id(request):
    cart = request.session.session_key
    if not cart:
        cart=request.session.create()
    return cart


def add_cart(request, product_id):
    product = Product.objects.get(id=product_id)
    current_user = request.user

    # 1. Get or create the guest cart session (still needed for backup/guest tracking)
    try:
        cart = Cart.objects.get(cart_id=cart_id(request))
    except Cart.DoesNotExist:
        cart = Cart.objects.create(cart_id=cart_id(request))
    cart.save()

    try:
        # 2. Extract variations from the POST request
        product_variation = []
        if request.method == 'POST':
            for item in request.POST:
                key = item
                value = request.POST[key]
                if key == 'csrfmiddlewaretoken':
                    continue
                try:
                    variation = Variation.objects.get(product=product, variation_category=key, variation_value=value)
                    product_variation.append(variation)
                except Variation.DoesNotExist:
                    pass

        # 3. Handle CartItem querying based on user authentication status
        if current_user.is_authenticated:
            cart_item_filter = CartItem.objects.filter(product=product, user=current_user)
        else:
            cart_item_filter = CartItem.objects.filter(product=product, cart=cart)

        # 4. Check if a matching cart item configuration exists
        if cart_item_filter.exists():
            id_list = []
            ex_var_item = []

            # Extract existing variations and item IDs
            for item in cart_item_filter:
                existing_variation = item.variations.all()
                ex_var_item.append(list(existing_variation))
                id_list.append(item.id)

            # Sort configurations to properly match list structures
            product_variation.sort(key=lambda x: x.id)
            for items in ex_var_item:
                items.sort(key=lambda x: x.id)

            # If an item with identical variations exists, increment quantity
            if product_variation in ex_var_item:
                index = ex_var_item.index(product_variation)
                item_id = id_list[index]
                item = CartItem.objects.get(product=product, id=item_id)
                item.quantity += 1
                item.save()
            else:
                # Create a new CartItem configuration for this user/session
                if current_user.is_authenticated:
                    item = CartItem.objects.create(product=product, quantity=1, user=current_user, cart=cart)
                else:
                    item = CartItem.objects.create(product=product, quantity=1, cart=cart)

                if len(product_variation) > 0:
                    item.variations.clear()
                    item.variations.add(*product_variation)
                item.save()
        else:
            # 5. Create a brand new CartItem if none existed for this product
            if current_user.is_authenticated:
                cart_item = CartItem.objects.create(product=product, quantity=1, user=current_user, cart=cart)
            else:
                cart_item = CartItem.objects.create(product=product, quantity=1, cart=cart)

            if len(product_variation) > 0:
                cart_item.variations.clear()
                cart_item.variations.add(*product_variation)
            cart_item.save()

    except Exception as e:
        print(f"Error adding to cart: {e}")  # Keeping this visible helps debug logic issues instead of silencing them
        pass

    return redirect('cart')

# Change cart_item=None to cart_items=None to avoid confusion
def cart(request, total=0, quantity=0, cart_items=None):
    tax = 0
    grand_total = 0
    try:
        # FIX: Changed cart_item(request) to cart_id(request)
        if request.user.is_authenticated:
            cart_items = CartItem.objects.filter(user=request.user)
        else:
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

@login_required(login_url='/accounts/login/')
def checkout(request,total=0, quantity=0, cart_items=None):
    tax = 0
    grand_total = 0
    try:
        # FIX: Changed cart_item(request) to cart_id(request)
        if request.user.is_authenticated:
            cart_items = CartItem.objects.filter(user=request.user)
        else:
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
    return render(request, 'store/checkout.html',context)
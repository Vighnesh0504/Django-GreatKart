
from django.shortcuts import render, redirect, get_object_or_404
from .forms import RegistrationForm
from .models import *

from django.contrib import messages, auth
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.urls import reverse
# Verification email
from django.contrib.sites.shortcuts import get_current_site
from django.template.loader import render_to_string
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import EmailMessage


from cart.views import *
from cart.models import Cart, CartItem
import requests

# Create your views here.
def register(request):

    if request.method == "POST":
        form = RegistrationForm(request.POST)
        if form.is_valid():
            first_name = form.cleaned_data['first_name']
            last_name = form.cleaned_data['last_name']
            email = form.cleaned_data['email']
            password = form.cleaned_data['password']
            phone_number=form.cleaned_data['phone']
            username=email.split('@')[0]
            user=Account.objects.create_user(first_name=first_name,last_name=last_name,username=username,email=email,password=password)
            user.phone = phone_number
            user.save()

            # USER ACTIVATION
            current_site = get_current_site(request)
            mail_subject = 'Please activate your account'
            message = render_to_string('accounts/account_verification_email.html', {
                'user': user,
                'domain': current_site,
                'uid': urlsafe_base64_encode(force_bytes(user.pk)),
                'token': default_token_generator.make_token(user),
            })
            to_email = email
            send_email = EmailMessage(mail_subject, message, to=[to_email])
            send_email.send()
            # messages.success(request, 'Thank you for registering with us. We have sent you a verification email to your email address [rathan.kumar@gmail.com]. Please verify it.')
            url = reverse('login') + f'?command=verification&email={email}'
            return redirect(url)

    else:
        form = RegistrationForm()
    return render(request,"accounts/register.html",{"form":form})


def login(request):
    if request.method == "POST":
        email = request.POST.get('email')
        password = request.POST.get('password')
        user=auth.authenticate(request,username=email,password=password)
        if user is not None:
            try:
                cart = Cart.objects.filter(cart_id=cart_id(request)).first()
                is_cart_item_exists=CartItem.objects.filter(cart=cart).exists()
                if is_cart_item_exists:
                    cart_item=CartItem.objects.filter(cart=cart)
                    product_variation=[]
                    for item in cart_item:
                        variation=item.variations.all()
                        product_variation.append(list(variation))
                    ex_var_list=[]
                    id=[]
                    cart_item = CartItem.objects.filter(user=user)
                    for item in cart_item:
                        existingvariation=item.variations.all()
                        ex_var_list.append(list(existingvariation))
                        id.append(item.id)

                    for pr in product_variation:
                        if pr in ex_var_list:
                            index=ex_var_list.index(pr)
                            itemid=id[index]
                            item=CartItem.objects.get(id=itemid)
                            item.quantity=item.quantity+1
                            item.user=user
                            item.save()
                        else:
                            cart_item=CartItem.objects.get(cart=cart)
                            for item in cart_item:
                                item.user=user
                                item.save()



                        # item.user=user
                        # item.save()
            except(TypeError, ValueError, OverflowError, Account.DoesNotExist):
                pass

            auth.login(request,user)
            messages.success(request,"Successfully logged in")
            url=request.META.get('HTTP_REFERER')
            try:
                query= requests.utils.urlparse(url).query
                params=dict(x.split('=') for x in query.split('&'))
                if 'next' in params:
                    nextpage=params['next']
                    return redirect(nextpage)
            except:
                return redirect("dashboard")
        else:
            messages.error(request,"Invalid Credentials")
            return redirect('login')
    return render(request,"accounts/login.html")
@login_required(login_url='accounts/login')
def logout(request):
    auth.logout(request)
    messages.success(request, "Successfully logged out")
    return redirect("login")


def activate(request, uidb64, token):
    try:
        uid = urlsafe_base64_decode(uidb64).decode()
        user = Account._default_manager.get(pk=uid)
    except(TypeError, ValueError, OverflowError, Account.DoesNotExist):
        user = None

    if user is not None and default_token_generator.check_token(user, token):
        user.is_active = True
        user.save()
        messages.success(request, 'Congratulations! Your account is activated.')
        return redirect('login')
    else:
        messages.error(request, 'Invalid activation link')
        return redirect('register')

@login_required(login_url='accounts/login')
def dashboard(request):
    return render(request,"accounts/dashboard.html")

def forgotpassword(request):
    if request.method == "POST":
        email = request.POST.get('email')
        if Account.objects.filter(email=email).exists():
            user = Account.objects.get(email__exact=email)
            # Forgot Password
            current_site = get_current_site(request)
            mail_subject = 'Forgot Password'
            message = render_to_string('accounts/reset_password_verification.html', {
                'user': user,
                'domain': current_site,
                'uid': urlsafe_base64_encode(force_bytes(user.pk)),
                'token': default_token_generator.make_token(user),
            })
            to_email = email
            send_email = EmailMessage(mail_subject, message, to=[to_email])
            send_email.send()
            messages.success(request, "Password Email message has been sent successfully")
            return redirect('login')
        else:
            messages.error(request, "Email does not exist")
            return redirect('forgotpassword')

    return render(request,"accounts/forgotpassword.html")

def resetpassword_validate(request,uidb64,token):
    try:
        uid = urlsafe_base64_decode(uidb64).decode()
        user = Account._default_manager.get(pk=uid)
    except(TypeError, ValueError, OverflowError, Account.DoesNotExist):
        user = None

    if user is not None and default_token_generator.check_token(user, token):
        request.session['uid'] = uid
        messages.success(request, 'Please reset your password')
        return redirect('resetPassword')
    else:
        messages.error(request, 'This link has been expired!')
        return redirect('login')

def resetPassword(request):

    if request.method == 'POST':
        password = request.POST['password']
        confirm_password = request.POST['confirm_password']

        if password == confirm_password:
            uid = request.session.get('uid')
            user = Account.objects.get(pk=uid)
            user.set_password(password)
            user.save()
            messages.success(request, 'Password reset successful')
            return redirect('login')
        else:
            messages.error(request, 'Password do not match!')
            return redirect('resetPassword')
    else:
        return render(request, 'accounts/resetPassword.html')
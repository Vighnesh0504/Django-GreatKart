from django.contrib import admin
from django.urls import path,include


from .views import *
from django.conf.urls.static import static
from django.conf import settings

urlpatterns = [
    path("register/",register,name="register"),
    path("login/",login,name="login"),
    path("logout/",logout,name="logout"),
    path("dashboard/",dashboard,name="dashboard"),
    path("activate/<uidb64>/<token>/",activate,name="activate"),
    path('resetpassword_validate/<uidb64>/<token>/',resetpassword_validate, name='resetpassword_validate'),
    path('forgotpassword/',forgotpassword, name='forgotpassword'),
    path('resetpassword/',resetPassword, name='resetPassword'),
]

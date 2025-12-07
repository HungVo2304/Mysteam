from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from store.forms import CustomUserCreationForm, CustomUserChangeForm
from store.models import CustomUser, Category, Product, CartItem, Order, OrderDetail, Comments, Confirmation


class CustomUserAdmin(UserAdmin):
    add_form = CustomUserCreationForm
    form = CustomUserChangeForm
    model = CustomUser
    list_display = ["username", "email", "first_name", "last_name", "email", "phone_number", "address"]

    filter_horizontal = ()
    list_filter = ()
    fieldsets = ()


# Register your models here.
admin.site.register(CustomUser, CustomUserAdmin)
admin.site.register(Category)
admin.site.register(Product)
admin.site.register(CartItem)
admin.site.register(Order)
admin.site.register(OrderDetail)
admin.site.register(Comments)
admin.site.register(Confirmation)

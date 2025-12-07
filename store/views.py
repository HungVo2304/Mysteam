import json
from typing import Any
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models.query import QuerySet, RawQuerySet
from django.db.models import Sum, F
from django.http import JsonResponse
from django.urls import reverse_lazy
from django.views import generic
from django.views.generic import CreateView
from django.core import serializers
from django.conf import settings
from django.core.mail import send_mail
from django.template.loader import render_to_string

from store.forms import CustomUserCreationForm
from store.models import Product, CartItem, Order, OrderDetail, Comments, Confirmation

# Create your views here.
class SignUpView(CreateView):
    form_class = CustomUserCreationForm
    success_url = reverse_lazy('login')
    template_name = 'registration/signup.html'


class HomeView(LoginRequiredMixin, generic.ListView):
    model = Product
    template_name = 'home.html'
    context_object_name = 'products'
    queryset = Product.objects.all().order_by('release_date')
    paginate_by = 4

class CartView(LoginRequiredMixin, generic.ListView):
    template_name = 'cart.html'
    model = CartItem
    context_object_name = 'items'

    def get_queryset(self):
        return super().get_queryset().filter(user=self.request.user.id)
    
    def get_context_data(self, *, object_list=None, **kwargs):
        context = super().get_context_data(**kwargs)
        aggregate = self.get_queryset().aggregate(total=Sum(F('product__price') * F('quantity')))
        context['total'] = aggregate['total']
        return context
    
    def post(self, request, *args, **kwargs):
        data = json.loads(request.body.decode('utf-8'))
        cartItem, created = CartItem.objects.get_or_create(user=request.user,product_id=data.get('product_id'))
        if not created:
            cartItem.quantity +=1
            cartItem.save()
        return JsonResponse({'status': 'success'})

    def put(self, request, *args, **kwargs):
        data = json.loads(request.body.decode('utf-8'))
        cart_item = CartItem.objects.get(pk=data.get('cart_id'))
        cart_item.quantity = data.get('quantity')
        cart_item.save()
        return JsonResponse({'status': 'success'})

    def delete(self, request, *args, **kwargs):
        data = json.loads(request.body.decode('utf-8'))
        cartitemdelete = CartItem.objects.get(pk=data.get('cart_id'))
        cartitemdelete.delete()
        return JsonResponse({'status': 'success'})
    

class CheckoutView(LoginRequiredMixin, generic.ListView):
    model = CartItem
    template_name = 'checkout.html'
    context_object_name = 'items'

    def get_queryset(self):
        return super().get_queryset().filter(user=self.request.user.id)
    
    def get_context_data(self, *, object_list=None, **kwargs):
        context = super().get_context_data(**kwargs)
        aggregate = self.get_queryset().aggregate(total=Sum(F('product__price') * F('quantity')))
        context['total'] = aggregate['total']
        items_json = serializers.serialize('json', self.get_queryset())
        context['items_json'] = items_json
        return context
    
    def post(self, request, *args, **kwargs):
        data = json.loads(request.body.decode('utf-8'))
        order = Order.objects.create(user_id=self.request.user.id, total_price=data.get('price'))
        items = data.get('items')
        for i in items :
            orderdetail = OrderDetail.objects.create(order=order, product_id=i['product'], quantity=i['quantity'])
            Cartitem = CartItem.objects.get(user=request.user,product_id=i['product'])
            Cartitem.delete()
        order_items = OrderDetail.objects.filter(order_id=order.id)
        html_content = render_to_string('mail.html', {'username': request.user.username, 'items': order_items, 'total': order.total_price})
        send_mail(
            subject='Recent transaction',
            message='Thank you for purchase!',
            from_email=settings.EMAIL_HOST_USER,
            recipient_list=[request.user.email],
            html_message=html_content
        )
        return JsonResponse({'status': 'success'})
    
class Userprofile(LoginRequiredMixin, generic.TemplateView):
    template_name = 'userprofile.html'

class ProductView(LoginRequiredMixin, generic.DetailView):
    model = Product
    template_name = 'product.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        comments = Comments.objects.filter(product=self.object)
        context['comments'] = comments
        return context
    
    def post(self, request, *args, **kwargs):
        data = json.loads(request.body.decode('utf-8'))
        commet = Comments.objects.create(user_id=self.request.user.id, product_id=data.get('product_id'),content=data.get('content'))
        return JsonResponse({'status': 'success'})

class SearchView(LoginRequiredMixin, generic.ListView):
    model = Product
    template_name = 'search.html'
    context_object_name = 'products'
    queryset = Product.objects.all().order_by('release_date')
    paginate_by = 4


    def get_queryset(self):
        search_query = self.request.GET.get('keyword', '')
        return Product.objects.filter(name__contains=search_query)

class Orderlist(LoginRequiredMixin, generic.ListView):
    model = Order
    template_name = 'order.html'
    context_object_name = 'orders'
    queryset = Order.objects.all().order_by('created_date')

    def get_queryset(self):
        return super().get_queryset().filter(user=self.request.user.id)
    
class ConfirmationView(LoginRequiredMixin, generic.TemplateView):
    template_name = 'confirmation.html'
    model = Confirmation
    context_object_name = 'Confirmation'
    
    def post(self, request, *args, **kwargs):
        data = json.loads(request.body.decode('utf-8'))
        confirm = Confirmation.objects.create(user_id=self.request.user.id)
        return JsonResponse({'status': 'success'})

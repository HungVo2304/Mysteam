from django.urls import path

from store.views import HomeView, SignUpView, CartView, CheckoutView, Userprofile, ProductView, SearchView, Orderlist, ConfirmationView

app_name = "store"
urlpatterns = [
    path('', HomeView.as_view(), name='home'),
    path('cart/', CartView.as_view(), name='cart'),
    path('checkout/', CheckoutView.as_view(), name='checkout'),
    path('accounts/signup/', SignUpView.as_view(), name='signup'),
    path('userprofile/', Userprofile.as_view(), name='user'),
    path('productview/<int:pk>/', ProductView.as_view(), name='productview'),
    path('search/', SearchView.as_view() ,name='search'),
    path('order/', Orderlist.as_view() ,name='order'),
    path('confirmation/', ConfirmationView.as_view() ,name='confirmation')
]

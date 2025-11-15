from django.urls import path
from . import views

app_name = 'pages'

urlpatterns = [
    path('', views.index, name='index'),
    path('catalog/', views.catalog, name='catalog'),
    path('catalog/<slug:category_slug>/', views.catalog, name='category_detail'),
    path('product/<slug:slug>/', views.product_detail, name='product_detail'),

    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    path('profile/', views.profile, name='profile'),
    path('tickets/', views.tickets, name='tickets'),
    path('favorites/', views.favorites, name='favorites'),

    path('comment/add/<int:product_id>/', views.add_comment, name='add_comment'),
    path('favorite/toggle/<int:tour_id>/', views.toggle_favorite, name='toggle_favorite'),
    path('cart/', views.cart_view, name='cart'),
    path('cart/add/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/remove/<int:item_id>/', views.remove_from_cart, name='remove_from_cart'),

    path('order/create/', views.create_order, name='create_order'),
    path('order/success/', views.order_success, name='order_success'),
    path('create-checkout-session/', views.create_checkout_session, name='create_checkout_session'),
    path('payment/success/', views.payment_success, name='payment_success'),
    path('payment/cancel/', views.payment_cancel, name='payment_cancel'),
]



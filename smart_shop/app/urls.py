from django.urls import path
from . import views

urlpatterns = [
    # Pages
    path('', views.home, name='home'),
    path('shop/', views.shop_all, name='shop_all'),
    path('shop-all/index', views.shop_all),            # keep old URL working
    path('products/<slug:slug>/', views.product_detail, name='product_detail'),
    path('wishlist/', views.wishlist, name='wishlist'),
    path('checkout/', views.checkout, name='checkout'),
    path('orders/<uuid:order_id>/', views.order_confirmation, name='order_confirmation'),
    path('track/', views.order_tracking, name='order_tracking'),

    # Cart actions
    path('cart/add/', views.add_to_cart, name='add_to_cart'),
    path('cart/remove/<slug:product_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('cart/update/<slug:product_id>/', views.update_cart_quantity, name='update_cart_quantity'),

    # Wishlist toggle
    path('wishlist/toggle/<slug:slug>/', views.toggle_wishlist, name='toggle_wishlist'),

    # AJAX
    path('api/search/', views.search_suggestions, name='search_suggestions'),
]
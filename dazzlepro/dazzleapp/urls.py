from django.urls import path
from dazzleapp import views

urlpatterns = [
    # Homepage
    path('', views.html, name='home'),  # home or main banner

    # General Color test (optional)
    path('color/', views.show, name='show'),

    # CUSTOMER SIDE
    path('signup/', views.signup_view, name='customer_signup'),          # Customer signup
    path('user/login/', views.user_login, name='customer_login'),        # Customer login
    path('customer/dashboard/', views.sec_banner, name='customer_dashboard'),

    # SELLER SIDE
    path('seller/signup/', views.seller_signup, name='seller_signup'),   # Seller signup
    path('seller/login/', views.seller_login, name='seller_login'),      # ✅ FIX: consistent naming
    path('seller/dashboard/', views.seller_dashboard, name='seller_dashboard'),
    path("seller/cart/add/<int:product_id>",    views.sellers_add_to_cart,      name="seller_add_to_cart"),
    path("cart/seller_view",                         views.sellers_view_cart,        name="sellers_view_cart"),
    
    path("cart/seller_update/<int:product_id>/", views.seller_update_cart,      name="seller_update_cart"),
    path('seller_checkout/', views.seller_checkout_view, name='seller_checkout_view'), 
    path("cart/remove/<int:product_id>/", views.seller_remove_from_cart, name="seller_remove_from_cart"),


    # Shared
    path('logout/', views.user_logout, name='user_logout'),

    # cart operations

    path("cart/add/<int:product_id>/",    views.add_to_cart,      name="add_to_cart"),
    path("cart/user_view",                         views.view_cart,        name="view_cart"),
    path("cart/update/<int:product_id>/", views.update_cart,      name="update_cart"),
    path("cart/remove/<int:product_id>/", views.remove_from_cart, name="remove_from_cart"),
    path("checkout/",views.checkout_view,    name="checkout"),

     path('about/', views.about_page, name='about'),
     
    
]

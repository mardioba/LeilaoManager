from django.urls import path
from . import views

urlpatterns = [
    path('', views.product_list, name='product_list'),
    path('<slug:slug>/', views.product_detail, name='product_detail'),
    path('create/', views.create_product, name='create_product'),
    path('<slug:slug>/edit/', views.edit_product, name='edit_product'),
    path('<slug:slug>/bid/', views.place_bid, name='place_bid'),
    path('<slug:slug>/watch/', views.toggle_watch, name='toggle_watch'),
    path('my-watches/', views.my_watches, name='my_watches'),
    path('faq/', views.faq_list, name='faq'),
    path('<slug:slug>/shipping-info/', views.get_shipping_info, name='shipping_info'),
]

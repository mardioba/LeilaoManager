from django.urls import path
from . import views

urlpatterns = [
    path('<slug:slug>/checkout/', views.checkout, name='checkout'),
    path('<str:shipping_id>/', views.shipping_detail, name='shipping_detail'),
    path('my-shipments/', views.my_shipments, name='my_shipments'),
    path('my-purchases/', views.my_purchases, name='my_purchases'),
]

from django.urls import path
from . import views

urlpatterns = [
    path('auctioneer/', views.auctioneer_dashboard, name='auctioneer_dashboard'),
    path('bidder/', views.bidder_dashboard, name='bidder_dashboard'),
    path('admin/', views.admin_dashboard, name='admin_dashboard'),
]

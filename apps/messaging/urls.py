from django.urls import path
from . import views

urlpatterns = [
    path('inbox/', views.inbox, name='inbox'),
    path('sent/', views.sent_messages, name='sent_messages'),
    path('<str:message_id>/', views.message_detail, name='message_detail'),
    path('send/', views.send_message, name='send_message'),
    path('send/<str:user_id>/', views.send_message, name='send_message_to'),
    path('tickets/', views.support_tickets, name='support_tickets'),
    path('tickets/create/', views.create_ticket, name='create_ticket'),
    path('tickets/<str:ticket_id>/', views.ticket_detail, name='ticket_detail'),
    path('feedback/', views.feedback_form_view, name='feedback'),
    path('contact/', views.contact_form_view, name='contact'),
]

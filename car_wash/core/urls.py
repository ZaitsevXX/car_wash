from django.urls import path
from . import views

urlpatterns = [
    path('', views.washer_list, name='washer_list'),
    path('washer/<int:pk>/', views.washer_detail, name='washer_detail'),
    path('washer/create/', views.washer_create, name='washer_create'),
    path('washer/<int:pk>/edit/', views.washer_edit, name='washer_edit'),

    path('order/create/', views.create_order, name='create_order'),
    path('order/<int:pk>/', views.order_detail, name='order_detail'),
    path('orders/', views.order_list, name='order_list'),

    path('clients/', views.client_list, name='client_list'),
    path('client/create/', views.client_create, name='client_create'),

    path('services/', views.service_list, name='service_list'),
    path('service/create/', views.service_create, name='service_create'),

    path('boxes/', views.box_list, name='box_list'),
    path('box/create/', views.box_create, name='box_create'),
]
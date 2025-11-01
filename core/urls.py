from django.urls import path
from . import views


urlpatterns = [
    path('', views.floor_plan, name='floor_plan'),
    path('tables/<int:table_id>/order/', views.create_order_for_table, name='create_order'),
    path('orders/<int:order_id>/', views.view_order, name='view_order'),
    path('orders/<int:order_id>/add-items/', views.add_items, name='add_items'),
    path('orders/<int:order_id>/bill/', views.billing, name='billing'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('bills/', views.view_bills, name='bills'),
    path('bill/<int:order_id>/print/', views.print_bill, name='print_bill'),

    path('api/tables/', views.api_tables, name='api_tables'),
    path('api/tables/<int:id>/occupy/', views.api_occupy_table, name='api_occupy_table'),
    path('api/menu/', views.api_menu, name='api_menu'),
    path('api/orders/', views.api_create_order, name='api_create_order'),
    path('api/orders/<int:id>/', views.api_order_detail, name='api_order_detail'),
    path('api/orders/<int:id>/add-items/', views.api_add_items, name='api_add_items'),
    path('api/orders/<int:id>/complete/', views.api_complete_order, name='api_complete_order'),
    path('api/payments/', views.api_payments, name='api_payments'),
]



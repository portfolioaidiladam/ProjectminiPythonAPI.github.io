# LittleLemonAPI/urls.py
from django.urls import path
from . import views

urlpatterns = [
    # Categories
    path('categories', views.CategoryView.as_view(), name='categories'),

    # Menu items
    path('menu-items', views.MenuItemsView.as_view(), name='menu-items'),
    path('menu-items/<int:pk>', views.SingleMenuItemView.as_view(), name='single-menu-item'),
    path('menu-items/featured', views.item_of_the_day_view, name='item-of-the-day'),

    # User group management
    path('groups/manager/users', views.managers_view, name='managers'),
    path('groups/delivery-crew/users', views.delivery_crew_view, name='delivery-crew'),

    # Cart
    path('cart/menu-items', views.CartView.as_view(), name='cart'),

    # Orders
    path('orders', views.OrderView.as_view(), name='orders'),
    path('orders/<int:pk>', views.SingleOrderView.as_view(), name='single-order'),
]
# LittleLemonAPI/views.py

from rest_framework import generics, status, viewsets
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, IsAdminUser, AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from django.contrib.auth.models import User, Group
from django.shortcuts import get_object_or_404
from .models import Category, MenuItem, Cart, Order, OrderItem
from .serializers import (
    CategorySerializer, MenuItemSerializer, CartSerializer,
    OrderSerializer, OrderCreateSerializer, UserSerializer
)
from .permissions import IsManager, IsDeliveryCrew, IsOwner
from datetime import date
from decimal import Decimal


# Category Views
class CategoryView(generics.ListCreateAPIView):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    
    def get_permissions(self):
        if self.request.method == 'POST':
            return [IsAdminUser()]
        return [AllowAny()]


# Menu Items Views
class MenuItemsView(generics.ListCreateAPIView):
    queryset = MenuItem.objects.all()
    serializer_class = MenuItemSerializer
    ordering_fields = ['price']
    filterset_fields = ['category', 'featured']
    search_fields = ['title']
    
    def get_permissions(self):
        if self.request.method == 'POST':
            return [IsAdminUser()]
        return [AllowAny()]


class SingleMenuItemView(generics.RetrieveUpdateDestroyAPIView):
    queryset = MenuItem.objects.all()
    serializer_class = MenuItemSerializer
    
    def get_permissions(self):
        if self.request.method == 'GET':
            return [AllowAny()]
        return [IsAdminUser()]


# Manager Group Management Views
@api_view(['GET', 'POST', 'DELETE'])
@permission_classes([IsAdminUser])
def managers_view(request):
    managers_group = Group.objects.get(name='Manager')
    
    if request.method == 'GET':
        managers = User.objects.filter(groups=managers_group)
        serializer = UserSerializer(managers, many=True)
        return Response(serializer.data)
    
    elif request.method == 'POST':
        username = request.data.get('username')
        if username:
            user = get_object_or_404(User, username=username)
            managers_group.user_set.add(user)
            return Response(
                {"message": "user added to the manager group"}, 
                status=status.HTTP_200_OK
            )
        return Response(
            {"message": "username required"}, 
            status=status.HTTP_400_BAD_REQUEST
        )
    
    elif request.method == 'DELETE':
        username = request.data.get('username')
        if username:
            user = get_object_or_404(User, username=username)
            managers_group.user_set.remove(user)
            return Response(
                {"message": "user removed from manager group"}, 
                status=status.HTTP_200_OK
            )
        return Response(
            {"message": "username required"}, 
            status=status.HTTP_400_BAD_REQUEST
        )


# Delivery Crew Management Views
@api_view(['GET', 'POST', 'DELETE'])
@permission_classes([IsManager])
def delivery_crew_view(request):
    delivery_group = Group.objects.get(name='Delivery crew')
    
    if request.method == 'GET':
        delivery_crew = User.objects.filter(groups=delivery_group)
        serializer = UserSerializer(delivery_crew, many=True)
        return Response(serializer.data)
    
    elif request.method == 'POST':
        username = request.data.get('username')
        if username:
            user = get_object_or_404(User, username=username)
            delivery_group.user_set.add(user)
            return Response(
                {"message": "user added to delivery crew"}, 
                status=status.HTTP_200_OK
            )
        return Response(
            {"message": "username required"}, 
            status=status.HTTP_400_BAD_REQUEST
        )
    
    elif request.method == 'DELETE':
        username = request.data.get('username')
        if username:
            user = get_object_or_404(User, username=username)
            delivery_group.user_set.remove(user)
            return Response(
                {"message": "user removed from delivery crew"}, 
                status=status.HTTP_200_OK
            )
        return Response(
            {"message": "username required"}, 
            status=status.HTTP_400_BAD_REQUEST
        )


# Cart Views
class CartView(generics.ListCreateAPIView, generics.DestroyAPIView):
    serializer_class = CartSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Cart.objects.filter(user=self.request.user)
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
    
    def delete(self, request, *args, **kwargs):
        Cart.objects.filter(user=self.request.user).delete()
        return Response(
            {"message": "All items removed from cart"}, 
            status=status.HTTP_200_OK
        )


# Order Views
class OrderView(generics.ListCreateAPIView):
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        if user.groups.filter(name='Manager').exists():
            return Order.objects.all()
        elif user.groups.filter(name='Delivery crew').exists():
            return Order.objects.filter(delivery_crew=user)
        else:
            return Order.objects.filter(user=user)
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return OrderCreateSerializer
        return OrderSerializer
    
    def create(self, request, *args, **kwargs):
        cart_items = Cart.objects.filter(user=request.user)
        if not cart_items.exists():
            return Response(
                {"message": "No items in cart"}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        total = sum(item.price for item in cart_items)
        order = Order.objects.create(user=request.user, total=total)
        
        for cart_item in cart_items:
            OrderItem.objects.create(
                order=order,
                menuitem=cart_item.menuitem,
                quantity=cart_item.quantity,
                unit_price=cart_item.unit_price,
                price=cart_item.price
            )
        
        cart_items.delete()
        
        serializer = OrderSerializer(order)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class SingleOrderView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        if user.groups.filter(name='Manager').exists():
            return Order.objects.all()
        elif user.groups.filter(name='Delivery crew').exists():
            return Order.objects.filter(delivery_crew=user)
        else:
            return Order.objects.filter(user=user)
    
    def update(self, request, *args, **kwargs):
        order = self.get_object()
        user = request.user
        
        # Managers can update delivery crew and status
        if user.groups.filter(name='Manager').exists():
            if 'delivery_crew' in request.data:
                delivery_crew_username = request.data.get('delivery_crew')
                if delivery_crew_username:
                    delivery_user = get_object_or_404(User, username=delivery_crew_username)
                    if delivery_user.groups.filter(name='Delivery crew').exists():
                        order.delivery_crew = delivery_user
                    else:
                        return Response(
                            {"message": "User is not in delivery crew"}, 
                            status=status.HTTP_400_BAD_REQUEST
                        )
            if 'status' in request.data:
                order.status = request.data.get('status')
        
        # Delivery crew can only update status
        elif user.groups.filter(name='Delivery crew').exists():
            if order.delivery_crew == user:
                if 'status' in request.data:
                    order.status = request.data.get('status')
            else:
                return Response(
                    {"message": "You can only update orders assigned to you"}, 
                    status=status.HTTP_403_FORBIDDEN
                )
        
        # Regular users can't update orders
        else:
            return Response(
                {"message": "You don't have permission to update orders"}, 
                status=status.HTTP_403_FORBIDDEN
            )
        
        order.save()
        serializer = self.get_serializer(order)
        return Response(serializer.data)
    
    def destroy(self, request, *args, **kwargs):
        if request.user.groups.filter(name='Manager').exists():
            return super().destroy(request, *args, **kwargs)
        return Response(
            {"message": "Only managers can delete orders"}, 
            status=status.HTTP_403_FORBIDDEN
        )


# Item of the Day View
@api_view(['GET', 'POST'])
def item_of_the_day_view(request):
    if request.method == 'GET':
        featured_items = MenuItem.objects.filter(featured=True)
        serializer = MenuItemSerializer(featured_items, many=True)
        return Response(serializer.data)
    
    elif request.method == 'POST':
        if not request.user.groups.filter(name='Manager').exists():
            return Response(
                {"message": "Only managers can update item of the day"}, 
                status=status.HTTP_403_FORBIDDEN
            )
        
        item_id = request.data.get('menuitem_id')
        if item_id:
            # Reset all featured items
            MenuItem.objects.update(featured=False)
            # Set new featured item
            item = get_object_or_404(MenuItem, id=item_id)
            item.featured = True
            item.save()
            
            serializer = MenuItemSerializer(item)
            return Response(serializer.data)
        
        return Response(
            {"message": "menuitem_id required"}, 
            status=status.HTTP_400_BAD_REQUEST
        )
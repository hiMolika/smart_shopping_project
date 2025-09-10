from django.urls import path
from . import views

urlpatterns = [
    path('search/', views.ProductSearchView.as_view(), name='product_search'),
    path('health/', views.health_check, name='health_check'),
    path('', views.api_info, name='api_info'),
]
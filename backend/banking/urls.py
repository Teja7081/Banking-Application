from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'accounts', views.AccountViewSet)
router.register(r'transactions', views.TransactionViewSet)

urlpatterns = [
    path('api/', include(router.urls)),
    path('api/deposit/', views.deposit, name='deposit'),
    path('api/withdraw/', views.withdraw, name='withdraw'),
    path('api/transfer/', views.transfer, name='transfer'),
    path('api/balance/', views.balance, name='balance'),
    path('api/transactions/', views.transaction_history, name='transaction_history'),
]
from django.urls import path
from .views import AccountsView, DeviceLoginRegisterView
from rest_framework.routers import DefaultRouter
from .views import AccountsView

router = DefaultRouter()
router.register('accounts', AccountsView, basename='accounts')
urlpatterns = [
    
   path('login/', DeviceLoginRegisterView.as_view(), name='device-login'),
  
]+router.urls
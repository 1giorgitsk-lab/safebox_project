
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from .views import RegisterView, UserViewSet, PasswordRecoveryView

router = DefaultRouter()
router.register(r'profile', UserViewSet, basename='user-profile')

urlpatterns = [
    path('register/', RegisterView.as_view(), name='auth_register'),
    path('login/', TokenObtainPairView.as_view(), name='token_obtain_pair'), # JWT Login
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('recovery/', PasswordRecoveryView.as_view(), name='password_recovery'),
    path('', include(router.urls)),
]
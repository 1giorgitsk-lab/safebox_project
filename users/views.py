from rest_framework import viewsets, status, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from .models import CustomUser
from .serializers import UserRegisterSerializer, UserSerializer, PasswordRecoverySerializer

class RegisterView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = UserRegisterSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            # გენერირდება JWT ტოკენი ავტომატური ლოგინისთვის რეგისტრაციის შემდეგ
            refresh = RefreshToken.for_user(user)
            return Response({
                "user": UserSerializer(user).context({'request': request}).data,
                "refresh": str(refresh),
                "access": str(refresh.access_token),
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UserViewSet(viewsets.ModelViewSet):
    """
    CRUD ოპერაციები იუზერისთვის.
    მოდიფიკაცია: იუზერს შეუძლია მხოლოდ თავისი პროფილის ნახვა/რედაქტირება/წაშლა.
    """
    queryset = CustomUser.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        # უსაფრთხოება: იუზერი ხედავს მხოლოდ საკუთარ თავს ბაზიდან
        return self.queryset.filter(id=self.request.user.id)


class PasswordRecoveryView(APIView):
    """ექაუნთის აღდგენა (Recovery Question-ით)"""
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = PasswordRecoverySerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.validated_data['user']
            user.set_password(serializer.validated_data['new_password'])
            user.save()
            return Response({"detail": "პაროლი წარმატებით შეიცვალა."}, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
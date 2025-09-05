from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from django.contrib.auth.models import User
from django.contrib.auth import authenticate
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework import status
from rest_framework.response import Response


# ✅ Custom response helper
def custom_response(success, status_code, data=None, message=""):
    return Response({
        "status": success,
        "status_code": status_code,
        "data": data if data else {},
        "message": message
    }, status=status_code)


# ✅ Helper to check first missing field
def first_missing_field(data, required_fields):
    for field in required_fields:
        if not data.get(field):
            return f"{field} is required"
    return None


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def protected_view(request):
    return custom_response(
        True,
        status.HTTP_200_OK,
        {"username": request.user.username},
        f"Hello {request.user.username}, this is a protected endpoint!"
    )

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def user_profile(request):
    return Response({
        "username": request.user.username,
        "email": request.user.email
    })

@api_view(['POST'])
@permission_classes([AllowAny])
def signup(request):
    username = request.data.get("username")
    email = request.data.get("email")
    password = request.data.get("password")

    # 🔹 Only return first missing field if any
    error = first_missing_field(request.data, ["username", "email", "password"])
    if error:
        return custom_response(False, status.HTTP_400_BAD_REQUEST, {}, error)

    # 🔹 Existing checks remain the same
    if User.objects.filter(username=username).exists():
        return custom_response(False, status.HTTP_400_BAD_REQUEST, {}, "Username already taken")
    if User.objects.filter(email=email).exists():
        return custom_response(False, status.HTTP_400_BAD_REQUEST, {}, "Email already registered")

    user = User.objects.create_user(username=username, email=email, password=password)
    refresh = RefreshToken.for_user(user)

    return custom_response(
        True,
        status.HTTP_201_CREATED,
        {"access": str(refresh.access_token), "refresh": str(refresh)},
        "User created successfully"
    )


@api_view(['POST'])
@permission_classes([AllowAny])
def login(request):
    email = request.data.get("email")
    password = request.data.get("password")

    # 🔹 Only return first missing field if any
    error = first_missing_field(request.data, ["email", "password"])
    if error:
        return custom_response(False, status.HTTP_400_BAD_REQUEST, {}, error)

    try:
        username = User.objects.get(email=email).username
    except User.DoesNotExist:
        return custom_response(False, status.HTTP_401_UNAUTHORIZED, {}, "Invalid credentials")

    user = authenticate(username=username, password=password)
    if user:
        refresh = RefreshToken.for_user(user)
        return custom_response(
            True,
            status.HTTP_200_OK,
            {
                "access": str(refresh.access_token),
                "refresh": str(refresh),
                "user": {
                    "id": user.id,
                    "username": user.username,
                    "email": user.email,
                }
            },
            "Login successful"
        )

    return custom_response(False, status.HTTP_401_UNAUTHORIZED, {}, "Invalid credentials")

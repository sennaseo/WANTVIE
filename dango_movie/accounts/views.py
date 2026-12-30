from datetime import timedelta

from django.contrib.auth import get_user_model
from django.db import transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.utils.crypto import get_random_string
from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.decorators import api_view, permission_classes, throttle_classes
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import AnonRateThrottle

from accounts.serializers import ProfileSerializer
from movies.models import Playlist
from movies.serializers import PlaylistSerializer

User = get_user_model()


@extend_schema(responses=ProfileSerializer)
@api_view(["GET"])
def profile(request, user_id):
    user = get_object_or_404(User, pk=user_id)
    return Response(ProfileSerializer(user, context={"request": request}).data)


@extend_schema(responses=PlaylistSerializer(many=True))
@api_view(["GET"])
def user_playlists(request, user_id):
    """사용자가 만든 플레이리스트."""
    user = get_object_or_404(User, pk=user_id)
    playlists = user.created_playlists.filter(playlist_type=Playlist.Kind.CUSTOM, is_active=True)
    return Response(PlaylistSerializer(playlists.select_related("creator"), many=True).data)


@extend_schema(request=None, responses=ProfileSerializer)
@api_view(["POST"])
@permission_classes([IsAuthenticated])
def toggle_follow(request, user_id):
    if request.user.pk == user_id:
        raise ValidationError({"detail": "자기 자신을 팔로우할 수 없습니다."})
    user = get_object_or_404(User, pk=user_id)
    if user.followers.filter(pk=request.user.pk).exists():
        request.user.followings.remove(user)
    else:
        request.user.followings.add(user)
    return Response(ProfileSerializer(user, context={"request": request}).data)


@extend_schema(responses=ProfileSerializer(many=True))
@api_view(["GET"])
def follower_list(request, user_id):
    users = get_object_or_404(User, pk=user_id).followers.all()
    return Response(ProfileSerializer(users, many=True, context={"request": request}).data)


@extend_schema(responses=ProfileSerializer(many=True))
@api_view(["GET"])
def following_list(request, user_id):
    users = get_object_or_404(User, pk=user_id).followings.all()
    return Response(ProfileSerializer(users, many=True, context={"request": request}).data)


class GuestThrottle(AnonRateThrottle):
    scope = "guest"


@extend_schema(request=None, responses=dict)
@api_view(["POST"])
@permission_classes([AllowAny])
@throttle_classes([GuestThrottle])
def guest_login(request):
    """가입 없이 둘러보는 임시 계정. 방문자마다 따로 만들고 하루 뒤 지운다."""
    with transaction.atomic():
        expired = User.objects.filter(is_guest=True, date_joined__lt=timezone.now() - timedelta(days=1))
        Playlist.objects.filter(creator__in=expired).delete()
        expired.delete()
        user = User(username=f"guest_{get_random_string(8).lower()}", is_guest=True)
        user.set_unusable_password()
        user.save()
        token = Token.objects.create(user=user)
    return Response({"key": token.key}, status=status.HTTP_201_CREATED)

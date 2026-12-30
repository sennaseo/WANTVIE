from rest_framework import generics
from rest_framework.permissions import IsAuthenticated

from movies.models import Playlist
from movies.permissions import IsOwnerOrReadOnly
from movies.serializers import PlaylistDetailSerializer, PlaylistSerializer


class PlaylistListCreate(generics.ListCreateAPIView):
    """내가 만든 플레이리스트 조회와 생성."""

    permission_classes = [IsAuthenticated]

    def get_serializer_class(self):
        return PlaylistDetailSerializer if self.request.method == "POST" else PlaylistSerializer

    def get_queryset(self):
        return Playlist.objects.filter(
            creator=self.request.user, playlist_type=Playlist.Kind.CUSTOM, is_active=True
        ).select_related("creator")

    def perform_create(self, serializer):
        serializer.save(creator=self.request.user, playlist_type=Playlist.Kind.CUSTOM)


class PlaylistDetail(generics.RetrieveUpdateDestroyAPIView):
    """조회는 누구나, 수정과 삭제는 만든 사람만."""

    queryset = Playlist.objects.filter(is_active=True).select_related("creator")
    serializer_class = PlaylistDetailSerializer
    permission_classes = [IsOwnerOrReadOnly]
    owner_field = "creator"

    def perform_destroy(self, playlist):
        playlist.is_active = False
        playlist.save(update_fields=["is_active"])

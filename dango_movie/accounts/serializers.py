from django.contrib.auth import get_user_model
from rest_framework import serializers


class ProfileSerializer(serializers.ModelSerializer):
    followers_count = serializers.IntegerField(source="followers.count", read_only=True)
    followings_count = serializers.IntegerField(source="followings.count", read_only=True)
    is_following = serializers.SerializerMethodField()

    class Meta:
        model = get_user_model()
        fields = ["id", "username", "followers_count", "followings_count", "is_following"]

    def get_is_following(self, user) -> bool:
        me = self.context["request"].user
        return me.is_authenticated and user.followers.filter(pk=me.pk).exists()

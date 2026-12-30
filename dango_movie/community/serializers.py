from rest_framework import serializers

from community.models import TheaterReview, TicketComment, TicketPost


class TheaterReviewSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source="user.username", read_only=True)

    class Meta:
        model = TheaterReview
        fields = ["id", "user", "username", "movie_title", "theater", "rating", "content", "created_at"]
        read_only_fields = ["user"]


class TicketCommentSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source="user.username", read_only=True)

    class Meta:
        model = TicketComment
        fields = ["id", "user", "username", "content", "created_at"]
        read_only_fields = ["user"]


class TicketPostSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source="user.username", read_only=True)
    comments = TicketCommentSerializer(many=True, read_only=True)

    class Meta:
        model = TicketPost
        fields = [
            "id", "user", "username", "category", "movie_title", "theater", "showing_at",
            "seats", "price", "content", "is_completed", "comments", "created_at",
        ]
        read_only_fields = ["user"]

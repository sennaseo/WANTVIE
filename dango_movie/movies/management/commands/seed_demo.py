from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from community.models import TheaterReview, TicketComment, TicketPost
from movies.clients import demo
from movies.models import Comment, Movie, Playlist, Review
from movies.services.movies import save_movies

USERS = ["영화탐험가", "심야상영관", "팝콘두개", "엔딩크레딧"]

REVIEWS = {
    157336: [
        (0, 5, "우주 장면보다 아버지와 딸 이야기가 더 오래 남았습니다. 음악이 정말 좋아요."),
        (1, 4, "도킹 장면에서 숨을 못 쉬었습니다. 다만 후반부 설명이 조금 길어요."),
        (2, 3, "영상은 최고인데 과학 설명이 어려워서 한 번 더 봐야 이해될 것 같아요."),
        (3, 5, "극장에서 다시 보고 싶은 영화 1순위입니다."),
    ],
    496243: [
        (0, 5, "웃다가 어느 순간 웃을 수 없게 됩니다. 계단 연출이 인상적이에요."),
        (2, 5, "배우들 호흡이 완벽합니다. 반지하 창문 장면이 계속 생각나요."),
        (3, 4, "후반 분위기 전환이 강해서 가볍게 보기는 어렵습니다."),
    ],
    313369: [
        (1, 5, "첫 고속도로 장면부터 끝까지 눈과 귀가 즐겁습니다."),
        (2, 3, "노래는 좋았지만 결말이 취향은 아니었어요."),
    ],
    372058: [
        (0, 5, "비 오는 날 보기 좋은 영화. 하늘 색감이 정말 예뻐요."),
        (3, 4, "이야기가 조금 복잡하지만 마지막에 다 이어집니다."),
    ],
}

COMMENTS = [
    (157336, 0, 3, "저도 책장 장면에서 울었어요."),
    (157336, 1, 0, "후반부는 두 번째 볼 때 더 좋았습니다."),
    (496243, 0, 1, "계단 이야기에 공감합니다."),
]

PLAYLISTS = [
    (0, "비 오는 밤에 혼자 보기", "조용히 몰입하기 좋은 영화", [157336, 372058, 38, 329865]),
    (1, "반전이 있는 영화", "결말을 모르고 봐야 합니다", [496243, 27205, 11324, 670, 807]),
    (2, "음악이 남는 영화", "보고 나면 음악을 찾게 됩니다", [313369, 244786, 424694, 354912]),
]

THEATER_REVIEWS = [
    (0, "듄: 파트 2", "용산 아이맥스관", 5, "F열 중앙이 화면이 꽉 차고 목도 편합니다. 저음이 의자까지 울려요."),
    (1, "오펜하이머", "왕십리 아이맥스관", 4, "소리는 만족스럽지만 앞쪽 좌석은 화면을 올려다봐야 합니다."),
    (3, "라라랜드", "코엑스 돌비시네마", 5, "검은색 표현이 좋아서 밤 장면이 특히 예뻤습니다."),
]

TICKETS = [
    (2, "exchange", "인터스텔라", "용산 아이맥스관", 3, "H12, H13", 36000, "같은 날 저녁 시간대로 교환 원합니다."),
    (3, "transfer", "기생충", "씨네큐브", 5, "C7", 9000, "일정이 생겨 정가에 양도합니다."),
    (0, "cancel", "라라랜드", "코엑스 돌비시네마", 6, "두 자리 연석", 34000, "취소표가 나오면 알려 주세요."),
]


class Command(BaseCommand):
    help = "둘러보기용 예시 사용자, 리뷰, 플레이리스트, 게시글을 만든다. 여러 번 실행해도 늘어나지 않는다."

    @transaction.atomic
    def handle(self, *args, **options):
        User = get_user_model()
        users = []
        for name in USERS:
            user, created = User.objects.get_or_create(username=name)
            if created:
                user.set_unusable_password()
                user.save()
            users.append(user)
        users[0].followings.add(users[1], users[2])
        users[3].followings.add(users[0])

        # 실제 TMDB 정보로 이미 저장된 영화는 덮어쓰지 않는다.
        wanted = set(REVIEWS) | {i for *_, ids in PLAYLISTS for i in ids}
        existing = set(Movie.objects.filter(movie_id__in=wanted).values_list("movie_id", flat=True))
        save_movies([demo.movie(i) for i in sorted(wanted - existing)])
        movies = Movie.objects.in_bulk(wanted, field_name="movie_id")

        for movie_id, reviews in REVIEWS.items():
            for user, rank, content in reviews:
                Review.objects.get_or_create(
                    movie=movies[movie_id], user=users[user], defaults={"rank": rank, "content": content}
                )
        for movie_id, reviewer, user, content in COMMENTS:
            review = Review.objects.get(movie=movies[movie_id], user=users[reviewer])
            Comment.objects.get_or_create(review=review, user=users[user], content=content)

        for user, title, description, ids in PLAYLISTS:
            playlist, created = Playlist.objects.get_or_create(
                creator=users[user], title=title, playlist_type=Playlist.Kind.CUSTOM,
                defaults={"description": description},
            )
            if created:
                for movie_id in ids:
                    playlist.movies.add(movies[movie_id])
                playlist.like_users.set([u for u in users if u != users[user]][: 3 - user])

        for user, title, theater, rating, content in THEATER_REVIEWS:
            TheaterReview.objects.get_or_create(
                user=users[user], movie_title=title, theater=theater,
                defaults={"rating": rating, "content": content},
            )
        for user, category, title, theater, days, seats, price, content in TICKETS:
            showing_at = (timezone.localtime() + timedelta(days=days)).replace(
                hour=19, minute=30, second=0, microsecond=0
            )
            ticket, _ = TicketPost.objects.get_or_create(
                user=users[user], movie_title=title, theater=theater,
                defaults={
                    "category": category, "showing_at": showing_at,
                    "seats": seats, "price": price, "content": content,
                },
            )
            if category == "exchange":
                TicketComment.objects.get_or_create(
                    ticket=ticket, user=users[1], content="저녁 8시 G열 두 자리 있습니다. 교환 가능할까요?"
                )
        self.stdout.write(self.style.SUCCESS("예시 데이터를 준비했습니다."))

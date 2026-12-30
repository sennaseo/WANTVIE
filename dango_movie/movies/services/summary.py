import hashlib
import threading

from movies import clients
from movies.clients import summary as client
from movies.models import Movie, Review, ReviewSummary
from movies.services.movies import write_lock

MAX_REVIEWS = 50
MAX_LENGTH = 500

# 같은 영화의 요약을 동시에 누르면 AI를 한 번만 부른다.
# ponytail: 프로세스 하나 기준의 잠금. write_lock과 같은 한계다.
_movie_locks = {}


def _reviews(movie_id):
    rows = Review.objects.filter(movie__movie_id=movie_id).order_by("-created_at")
    return [{"rank": r.rank, "content": r.content[:MAX_LENGTH]} for r in rows[:MAX_REVIEWS]]


def _fingerprint(reviews, is_demo):
    return hashlib.sha256(repr((is_demo, reviews)).encode()).hexdigest()


def _result(saved, reviews, is_demo):
    if not reviews:
        saved = None  # 지운 리뷰의 내용이 요약에 남지 않게 한다.
    return {
        "summary": saved.content if saved else None,
        "review_count": saved.review_count if saved else len(reviews),
        "is_demo": saved.is_demo if saved else is_demo,
        "is_outdated": bool(saved) and saved.fingerprint != _fingerprint(reviews, is_demo),
        "updated_at": saved.updated_at if saved else None,
    }


def get(movie_id):
    saved = ReviewSummary.objects.filter(movie__movie_id=movie_id).first()
    return _result(saved, _reviews(movie_id), clients.demo_flags()["summary"])


def generate(movie_id):
    """리뷰가 바뀐 경우에만 AI를 부른다."""
    if not _reviews(movie_id):
        return get(movie_id)
    with _movie_locks.setdefault(movie_id, threading.Lock()):
        return _generate(movie_id)


def _generate(movie_id):
    is_demo = clients.demo_flags()["summary"]
    reviews = _reviews(movie_id)
    saved = ReviewSummary.objects.filter(movie__movie_id=movie_id).first()
    fingerprint = _fingerprint(reviews, is_demo)
    if reviews and (saved is None or saved.fingerprint != fingerprint):
        content = client.summarize(reviews)
        with write_lock:
            saved, _ = ReviewSummary.objects.update_or_create(
                movie=Movie.objects.get(movie_id=movie_id),
                defaults={
                    "content": content,
                    "review_count": len(reviews),
                    "fingerprint": fingerprint,
                    "is_demo": is_demo,
                },
            )
    return _result(saved, reviews, is_demo)

import hashlib

from movies import clients
from movies.clients import summary as client
from movies.models import Movie, Review, ReviewSummary
from movies.services.movies import write_lock

MAX_REVIEWS = 50
MAX_LENGTH = 500


def _reviews(movie_id):
    rows = Review.objects.filter(movie__movie_id=movie_id).order_by("-created_at")
    return [{"rank": r.rank, "content": r.content[:MAX_LENGTH]} for r in rows[:MAX_REVIEWS]]


def _fingerprint(reviews, is_demo):
    return hashlib.sha256(repr((is_demo, reviews)).encode()).hexdigest()


def _result(saved, reviews, is_demo):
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

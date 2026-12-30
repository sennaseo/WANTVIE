from rest_framework.routers import SimpleRouter

from community.views import TheaterReviewViewSet, TicketPostViewSet

router = SimpleRouter()
router.register("theater-reviews", TheaterReviewViewSet)
router.register("tickets", TicketPostViewSet)
urlpatterns = router.urls

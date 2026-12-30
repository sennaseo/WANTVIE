from django.contrib import admin

from community.models import TheaterReview, TicketComment, TicketPost

admin.site.register([TheaterReview, TicketPost, TicketComment])

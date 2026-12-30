from testapp.models import Movie


def watchlist_badge(request):
    return {
        'watchlist_count': Movie.objects.filter(is_watchlist=True).count(),
    }

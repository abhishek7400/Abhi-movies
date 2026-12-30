from django.contrib import admin

from testapp.models import Movie


class MovieAdmin(admin.ModelAdmin):
    list_display = ('moviename', 'rdate', 'genre', 'language', 'hero', 'heroine', 'rating', 'is_featured', 'is_watchlist')
    list_filter = ('genre', 'language', 'is_featured', 'is_watchlist')
    search_fields = ('moviename', 'hero', 'heroine', 'director')


admin.site.register(Movie, MovieAdmin)

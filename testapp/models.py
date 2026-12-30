from django.core.exceptions import ValidationError
from django.db import models


def validate_media_path(value):
    if not value:
        return
    allowed_prefixes = ('http://', 'https://', '/static/')
    if not value.startswith(allowed_prefixes):
        raise ValidationError(
            'Enter a valid image URL starting with https://, http://, or /static/.'
        )


GENRE_CHOICES = [
    ('', 'Select genre'),
    ('Action', 'Action'),
    ('Adventure', 'Adventure'),
    ('Comedy', 'Comedy'),
    ('Crime', 'Crime'),
    ('Drama', 'Drama'),
    ('Epic', 'Epic'),
    ('Fantasy', 'Fantasy'),
    ('Horror', 'Horror'),
    ('Mystery', 'Mystery'),
    ('Romance', 'Romance'),
    ('Sci-Fi', 'Sci-Fi'),
    ('Thriller', 'Thriller'),
]


class Movie(models.Model):
    rdate = models.DateField()
    moviename = models.CharField(max_length=100)
    hero = models.CharField(max_length=100)
    heroine = models.CharField(max_length=100)
    rating = models.IntegerField()

    # Extended movie website metadata (all optional so existing rows stay valid)
    genre = models.CharField(max_length=60, blank=True, default='')
    language = models.CharField(max_length=40, blank=True, default='')
    duration = models.PositiveIntegerField(
        blank=True,
        null=True,
        help_text='Runtime in minutes',
    )
    director = models.CharField(max_length=100, blank=True, default='')
    synopsis = models.TextField(blank=True, default='')
    poster_url = models.CharField(
        max_length=500,
        blank=True,
        default='',
        validators=[validate_media_path],
    )
    backdrop_url = models.CharField(
        max_length=500,
        blank=True,
        default='',
        validators=[validate_media_path],
    )
    trailer_url = models.URLField(max_length=500, blank=True, default='')
    is_watchlist = models.BooleanField(default=False)
    is_featured = models.BooleanField(default=False)

    def __str__(self):
        return f'{self.moviename} ({self.rdate.year})'

    @property
    def runtime_display(self):
        if not self.duration:
            return ''
        hours, mins = divmod(self.duration, 60)
        if hours and mins:
            return f'{hours}h {mins}m'
        if hours:
            return f'{hours}h'
        return f'{mins}m'

    @property
    def rating_tier(self):
        if self.rating >= 8:
            return 'high'
        if self.rating >= 5:
            return 'mid'
        return 'low'

    @property
    def rating_label(self):
        if self.rating >= 9:
            return 'Masterpiece'
        if self.rating >= 8:
            return 'Critically Acclaimed'
        if self.rating >= 6:
            return 'Crowd Pleaser'
        if self.rating >= 4:
            return 'Mixed Reviews'
        return 'Skip'

    @property
    def effective_backdrop(self):
        return self.backdrop_url or self.poster_url

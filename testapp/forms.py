from django import forms
from testapp.models import GENRE_CHOICES, Movie


class MovieForm(forms.ModelForm):
    genre = forms.ChoiceField(
        choices=GENRE_CHOICES,
        required=False,
        widget=forms.Select(attrs={'class': 'form-input form-select'}),
    )

    class Meta:
        model = Movie
        fields = (
            'moviename',
            'rdate',
            'genre',
            'language',
            'duration',
            'director',
            'hero',
            'heroine',
            'rating',
            'synopsis',
            'poster_url',
            'backdrop_url',
            'trailer_url',
            'is_featured',
            'is_watchlist',
        )
        labels = {
            'moviename': 'Movie Title',
            'rdate': 'Release Date',
            'genre': 'Genre',
            'language': 'Language',
            'duration': 'Runtime (minutes)',
            'director': 'Director',
            'hero': 'Lead Actor (Hero)',
            'heroine': 'Lead Actress (Heroine)',
            'rating': 'Rating (1–10)',
            'synopsis': 'Synopsis',
            'poster_url': 'Poster Image URL',
            'backdrop_url': 'Backdrop Banner URL',
            'trailer_url': 'Trailer URL',
            'is_featured': 'Feature in Hero Showcase',
            'is_watchlist': 'Save to Watchlist',
        }
        widgets = {
            'moviename': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': 'e.g. Interstellar',
                'autocomplete': 'off',
            }),
            'rdate': forms.DateInput(
                format='%Y-%m-%d',
                attrs={
                    'class': 'form-input',
                    'type': 'date',
                },
            ),
            'language': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': 'e.g. Telugu, Hindi, English',
                'autocomplete': 'off',
            }),
            'duration': forms.NumberInput(attrs={
                'class': 'form-input',
                'min': 1,
                'max': 600,
                'placeholder': 'e.g. 148',
            }),
            'director': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': 'Director name',
                'autocomplete': 'off',
            }),
            'hero': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': 'Lead actor name',
                'autocomplete': 'off',
            }),
            'heroine': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': 'Lead actress name',
                'autocomplete': 'off',
            }),
            'rating': forms.NumberInput(attrs={
                'class': 'form-input',
                'min': 1,
                'max': 10,
                'placeholder': '1 to 10',
            }),
            'synopsis': forms.Textarea(attrs={
                'class': 'form-input form-textarea',
                'rows': 4,
                'placeholder': 'Write a brief plot overview without spoilers...',
            }),
            'poster_url': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': 'https://... or /static/images/posters/...',
                'autocomplete': 'off',
            }),
            'backdrop_url': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': 'Optional wide banner image URL',
                'autocomplete': 'off',
            }),
            'trailer_url': forms.URLInput(attrs={
                'class': 'form-input',
                'placeholder': 'https://www.youtube.com/watch?v=...',
                'autocomplete': 'off',
            }),
            'is_featured': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'is_watchlist': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def clean_rating(self):
        rating = self.cleaned_data.get('rating')
        if rating is None or rating < 1 or rating > 10:
            raise forms.ValidationError('Please enter a rating between 1 and 10.')
        return rating

    def clean_duration(self):
        duration = self.cleaned_data.get('duration')
        if duration is not None and (duration < 1 or duration > 600):
            raise forms.ValidationError('Runtime should be between 1 and 600 minutes.')
        return duration

from django.contrib import messages
from django.db.models import Avg, Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from testapp.forms import MovieForm
from testapp.models import Movie


SORT_OPTIONS = {
    'date_desc': '-rdate',
    'date_asc': 'rdate',
    'rating_desc': '-rating',
    'rating_asc': 'rating',
    'name_asc': 'moviename',
}


def index_view(request):
    movies = Movie.objects.all()
    featured_movies = list(movies.filter(is_featured=True).order_by('-rating', '-rdate')[:5])
    if not featured_movies:
        featured_movies = list(movies.order_by('-rating', '-rdate')[:4])

    top_rated = movies.order_by('-rating', '-rdate')[:10]
    latest_movies = movies.order_by('-rdate', '-id')[:12]
    watchlist_movies = movies.filter(is_watchlist=True).order_by('-rdate', '-id')[:10]

    genres = (
        movies.exclude(genre='')
        .values_list('genre', flat=True)
        .distinct()
        .order_by('genre')
    )
    avg_rating = movies.aggregate(avg=Avg('rating'))['avg']

    context = {
        'featured_movies': featured_movies,
        'top_rated': top_rated,
        'latest_movies': latest_movies,
        'watchlist_movies': watchlist_movies,
        'genres': list(genres),
        'total_movies': movies.count(),
        'avg_rating': round(avg_rating, 1) if avg_rating is not None else None,
        'watchlist_count': movies.filter(is_watchlist=True).count(),
    }
    return render(request, 'testapp/index.html', context)


def list_movies(request):
    query = request.GET.get('q', '').strip()
    genre = request.GET.get('genre', '').strip()
    sort_key = request.GET.get('sort', 'date_desc')
    order_field = SORT_OPTIONS.get(sort_key, '-rdate')
    if sort_key not in SORT_OPTIONS:
        sort_key = 'date_desc'

    all_movies = Movie.objects.all()
    movies_list = all_movies
    if query:
        movies_list = movies_list.filter(
            Q(moviename__icontains=query)
            | Q(hero__icontains=query)
            | Q(heroine__icontains=query)
            | Q(director__icontains=query)
            | Q(genre__icontains=query)
            | Q(language__icontains=query)
        )
    if genre:
        movies_list = movies_list.filter(genre__iexact=genre)

    movies_list = movies_list.order_by(order_field, 'moviename')
    avg_rating = movies_list.aggregate(avg=Avg('rating'))['avg']
    genres = (
        all_movies.exclude(genre='')
        .values_list('genre', flat=True)
        .distinct()
        .order_by('genre')
    )

    context = {
        'movies_list': movies_list,
        'query': query,
        'active_genre': genre,
        'genres': list(genres),
        'sort_key': sort_key,
        'total_all': all_movies.count(),
        'result_count': movies_list.count(),
        'avg_rating': round(avg_rating, 1) if avg_rating is not None else None,
        'is_watchlist_page': False,
    }
    return render(request, 'testapp/listmovies.html', context)


def watchlist_view(request):
    movies_list = Movie.objects.filter(is_watchlist=True).order_by('-rating', '-rdate')
    avg_rating = movies_list.aggregate(avg=Avg('rating'))['avg']
    context = {
        'movies_list': movies_list,
        'query': '',
        'active_genre': '',
        'genres': [],
        'sort_key': 'rating_desc',
        'total_all': movies_list.count(),
        'result_count': movies_list.count(),
        'avg_rating': round(avg_rating, 1) if avg_rating is not None else None,
        'is_watchlist_page': True,
    }
    return render(request, 'testapp/listmovies.html', context)


def movie_detail_view(request, pk):
    movie = get_object_or_404(Movie, pk=pk)
    related_qs = Movie.objects.exclude(pk=movie.pk)
    if movie.genre:
        same_genre = list(related_qs.filter(genre__iexact=movie.genre).order_by('-rating', '-rdate')[:6])
        others = list(
            related_qs.exclude(genre__iexact=movie.genre).order_by('-rating', '-rdate')[: max(0, 6 - len(same_genre))]
        )
        related_movies = same_genre + others
    else:
        related_movies = list(related_qs.order_by('-rating', '-rdate')[:6])

    return render(request, 'testapp/movie_detail.html', {
        'movie': movie,
        'related_movies': related_movies,
    })


def add_movie_view(request):
    if request.method == 'POST':
        form = MovieForm(request.POST)
        if form.is_valid():
            movie = form.save()
            messages.success(request, f'"{movie.moviename}" has been added to your cinema catalog.')
            return redirect('movie_detail', pk=movie.pk)
    else:
        form = MovieForm()

    return render(request, 'testapp/addmovie.html', {
        'form': form,
        'is_edit': False,
        'page_title': 'Add New Movie',
    })


def edit_movie_view(request, pk):
    movie = get_object_or_404(Movie, pk=pk)
    if request.method == 'POST':
        form = MovieForm(request.POST, instance=movie)
        if form.is_valid():
            updated = form.save()
            messages.success(request, f'"{updated.moviename}" has been updated.')
            return redirect('movie_detail', pk=updated.pk)
    else:
        form = MovieForm(instance=movie)

    return render(request, 'testapp/addmovie.html', {
        'form': form,
        'movie': movie,
        'is_edit': True,
        'page_title': f'Edit {movie.moviename}',
    })


@require_POST
def toggle_watchlist_view(request, pk):
    movie = get_object_or_404(Movie, pk=pk)
    movie.is_watchlist = not movie.is_watchlist
    movie.save(update_fields=['is_watchlist'])

    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'ok': True,
            'is_watchlist': movie.is_watchlist,
            'watchlist_count': Movie.objects.filter(is_watchlist=True).count(),
            'movie_name': movie.moviename,
        })

    if movie.is_watchlist:
        messages.success(request, f'Added "{movie.moviename}" to your Watchlist.')
    else:
        messages.success(request, f'Removed "{movie.moviename}" from your Watchlist.')

    next_url = request.POST.get('next') or request.META.get('HTTP_REFERER')
    if next_url and next_url.startswith('/'):
        return redirect(next_url)
    return redirect('movie_detail', pk=movie.pk)


@require_POST
def delete_movie_view(request, pk):
    movie = get_object_or_404(Movie, pk=pk)
    movie_name = movie.moviename
    movie.delete()
    messages.success(request, f'"{movie_name}" was removed from your catalog.')
    return redirect('list_movies')

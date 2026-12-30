"""
URL configuration for movieproject project.
"""
from django.contrib import admin
from django.urls import path
from testapp import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.index_view, name='home'),
    path('movieslist/', views.list_movies, name='list_movies'),
    path('watchlist/', views.watchlist_view, name='watchlist'),
    path('addmovie/', views.add_movie_view, name='add_movie'),
    path('movies/<int:pk>/', views.movie_detail_view, name='movie_detail'),
    path('movies/<int:pk>/edit/', views.edit_movie_view, name='edit_movie'),
    path('movies/<int:pk>/watchlist/', views.toggle_watchlist_view, name='toggle_watchlist'),
    path('movies/<int:pk>/delete/', views.delete_movie_view, name='delete_movie'),
]

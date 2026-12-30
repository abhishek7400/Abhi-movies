import datetime

from django.test import TestCase
from django.urls import reverse

from testapp.models import Movie


class MovieWebsiteTests(TestCase):
    def setUp(self):
        self.movie_a = Movie.objects.create(
            rdate=datetime.date(2026, 12, 10),
            moviename='Inception',
            hero='Leonardo DiCaprio',
            heroine='Marion Cotillard',
            director='Christopher Nolan',
            genre='Sci-Fi',
            language='English',
            duration=148,
            synopsis='A thief enters dreams to plant an idea.',
            rating=9,
            is_featured=True,
            is_watchlist=True,
        )
        self.movie_b = Movie.objects.create(
            rdate=datetime.date(2026, 12, 20),
            moviename='Dune',
            hero='Timothee Chalamet',
            heroine='Zendaya',
            genre='Adventure',
            language='English',
            duration=155,
            rating=8,
            is_featured=False,
            is_watchlist=False,
        )

    def test_home_showcase_and_shelves(self):
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Inception')
        self.assertContains(response, 'Top Rated in Your Cinema')
        self.assertContains(response, 'Your Watchlist')
        self.assertEqual(response.context['total_movies'], 2)
        self.assertEqual(response.context['watchlist_count'], 1)

    def test_home_empty_state(self):
        Movie.objects.all().delete()
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Add Your First Movie')

    def test_catalog_search_genre_and_sort(self):
        resp_genre = self.client.get(reverse('list_movies'), {'genre': 'Sci-Fi'})
        self.assertEqual(resp_genre.status_code, 200)
        self.assertContains(resp_genre, 'Inception')
        self.assertNotContains(resp_genre, 'Dune')

        resp_search = self.client.get(reverse('list_movies'), {'q': 'Zendaya'})
        self.assertContains(resp_search, 'Dune')
        self.assertNotContains(resp_search, 'Inception')

        resp_sort = self.client.get(reverse('list_movies'), {'sort': 'rating_desc'})
        self.assertEqual(list(resp_sort.context['movies_list'])[0], self.movie_a)

    def test_movie_detail_page_and_related(self):
        response = self.client.get(reverse('movie_detail', args=[self.movie_a.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Christopher Nolan')
        self.assertContains(response, '2h 28m')
        self.assertContains(response, 'Masterpiece')
        self.assertContains(response, 'Dune')

    def test_watchlist_page_and_ajax_toggle(self):
        page_resp = self.client.get(reverse('watchlist'))
        self.assertEqual(page_resp.status_code, 200)
        self.assertContains(page_resp, 'Inception')
        self.assertNotContains(page_resp, 'Dune')

        ajax_resp = self.client.post(
            reverse('toggle_watchlist', args=[self.movie_b.pk]),
            HTTP_X_REQUESTED_WITH='XMLHttpRequest',
        )
        self.assertEqual(ajax_resp.status_code, 200)
        data = ajax_resp.json()
        self.assertTrue(data['ok'])
        self.assertTrue(data['is_watchlist'])
        self.assertEqual(data['watchlist_count'], 2)

    def test_add_movie_redirects_to_detail(self):
        response = self.client.post(
            reverse('add_movie'),
            {
                'moviename': 'Interstellar',
                'rdate': '2014-11-07',
                'genre': 'Sci-Fi',
                'language': 'English',
                'duration': 169,
                'director': 'Christopher Nolan',
                'hero': 'Matthew McConaughey',
                'heroine': 'Anne Hathaway',
                'rating': 10,
                'synopsis': 'Explorers travel through a wormhole in space.',
                'poster_url': '/static/images/posters/doom4.jpg',
                'is_featured': True,
                'is_watchlist': False,
            },
            follow=True,
        )
        movie = Movie.objects.get(moviename='Interstellar')
        self.assertRedirects(response, reverse('movie_detail', args=[movie.pk]))
        self.assertContains(response, '2h 49m')

    def test_form_rejects_invalid_rating_and_poster_url(self):
        response = self.client.post(
            reverse('add_movie'),
            {
                'moviename': 'Invalid Movie',
                'rdate': '2026-01-01',
                'hero': 'Actor',
                'heroine': 'Actress',
                'rating': 15,
                'poster_url': 'javascript:alert(1)',
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Please enter a rating between 1 and 10.')
        self.assertContains(response, 'Enter a valid image URL')

    def test_edit_movie_view(self):
        get_resp = self.client.get(reverse('edit_movie', args=[self.movie_a.pk]))
        self.assertEqual(get_resp.status_code, 200)
        self.assertContains(get_resp, 'value="2026-12-10"')

        post_resp = self.client.post(
            reverse('edit_movie', args=[self.movie_a.pk]),
            {
                'moviename': 'Inception Updated',
                'rdate': '2026-12-10',
                'genre': 'Sci-Fi',
                'language': 'English',
                'duration': 148,
                'hero': 'Leonardo DiCaprio',
                'heroine': 'Marion Cotillard',
                'rating': 10,
            },
            follow=True,
        )
        self.assertRedirects(post_resp, reverse('movie_detail', args=[self.movie_a.pk]))
        self.movie_a.refresh_from_db()
        self.assertEqual(self.movie_a.moviename, 'Inception Updated')

    def test_delete_movie_requires_post(self):
        get_resp = self.client.get(reverse('delete_movie', args=[self.movie_b.pk]))
        self.assertEqual(get_resp.status_code, 405)

        post_resp = self.client.post(reverse('delete_movie', args=[self.movie_b.pk]), follow=True)
        self.assertRedirects(post_resp, reverse('list_movies'))
        self.assertFalse(Movie.objects.filter(pk=self.movie_b.pk).exists())

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APITestCase

from .models import Post


class BlogTests(TestCase):

    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username='testuser',
            email='test@email.com',
            password='secret'
        )
        self.other = get_user_model().objects.create_user(
            username='other', password='secret')

        self.post = Post.objects.create(
            title='A good title',
            body='Nice body content',
            author=self.user,
        )

    def test_string_representation(self):
        post = Post(title='A sample title')
        self.assertEqual(str(post), post.title)

    def test_post_content(self):
        self.assertEqual(f'{self.post.title}', 'A good title')
        self.assertEqual(f'{self.post.author}', 'testuser')
        self.assertEqual(f'{self.post.body}', 'Nice body content')

    def test_post_list_view(self):
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Nice body content')
        self.assertTemplateUsed(response, 'home.html')

    def test_post_detail_view(self):
        response = self.client.get('/post/1/')
        no_reponse = self.client.get('/post/100000/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(no_reponse.status_code, 404)
        self.assertContains(response, 'A good title')
        self.assertTemplateUsed(response, 'post_detail.html')

    def test_user_blog_shows_only_their_posts(self):
        Post.objects.create(title='Other post', body='x', author=self.other)
        response = self.client.get(reverse('user_posts', args=['testuser']))
        self.assertContains(response, 'A good title')
        self.assertNotContains(response, 'Other post')
        response = self.client.get(reverse('user_posts', args=['nobody']))
        self.assertEqual(response.status_code, 404)

    def test_post_create_view(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse('post_new'), {
            'title': 'New Title',
            'body': 'New text',
            'author': self.other.pk,  # must be ignored
        }, follow=True)
        self.assertContains(response, 'New Title')
        self.assertContains(response, 'New text')
        self.assertEqual(Post.objects.get(title='New Title').author, self.user)

    def test_post_update_view(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse('post_edit', args=[self.post.pk]), {
            'title': 'Updated title',
            'body': 'Updated text',
        })
        self.assertEqual(response.status_code, 302)
        self.post.refresh_from_db()
        self.assertEqual(self.post.title, 'Updated title')

    def test_post_delete_view(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse('post_delete', args=[self.post.pk]))
        self.assertRedirects(response, reverse('home'))
        self.assertFalse(Post.objects.exists())

    def test_anonymous_user_is_sent_to_login(self):
        for url in [
            reverse('post_new'),
            reverse('post_edit', args=[self.post.pk]),
            reverse('post_delete', args=[self.post.pk]),
        ]:
            self.assertRedirects(
                self.client.post(url), f"{reverse('login')}?next={url}")

    def test_other_user_cannot_edit_or_delete(self):
        self.client.force_login(self.other)
        for name in ['post_edit', 'post_delete']:
            response = self.client.post(
                reverse(name, args=[self.post.pk]), {'title': 'x', 'body': 'x'})
            self.assertEqual(response.status_code, 403)
        self.post.refresh_from_db()
        self.assertEqual(self.post.title, 'A good title')


class PostAPITests(APITestCase):

    def setUp(self):
        User = get_user_model()
        self.user = User.objects.create_user('testuser', password='secret')
        self.other = User.objects.create_user('other', password='secret')
        self.post = Post.objects.create(
            title='A good title', body='Nice body content', author=self.user)
        self.list_url = reverse('api-post-list')
        self.detail_url = reverse('api-post-detail', args=[self.post.pk])

    def test_anyone_can_read(self):
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['count'], 1)
        self.assertEqual(self.client.get(self.detail_url).json(), {
            'id': self.post.pk,
            'title': 'A good title',
            'body': 'Nice body content',
            'author': 'testuser',
        })

    def test_filter_by_author(self):
        Post.objects.create(title='Other post', body='x', author=self.other)
        response = self.client.get(self.list_url, {'author': 'other'})
        self.assertEqual(
            [post['title'] for post in response.data['results']], ['Other post'])

    def test_create_uses_logged_in_user_as_author(self):
        self.client.force_authenticate(self.user)
        response = self.client.post(
            self.list_url, {'title': 'API post', 'body': 'Hi', 'author': 'other'})
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data['author'], 'testuser')

    def test_create_validates_data(self):
        self.client.force_authenticate(self.user)
        response = self.client.post(self.list_url, {'title': ''})
        self.assertEqual(response.status_code, 400)
        self.assertEqual(set(response.data), {'title', 'body'})

    def test_anonymous_user_cannot_write(self):
        response = self.client.post(self.list_url, {'title': 'x', 'body': 'x'})
        self.assertEqual(response.status_code, 403)
        self.assertEqual(self.client.delete(self.detail_url).status_code, 403)

    def test_only_author_can_update_and_delete(self):
        self.client.force_authenticate(self.other)
        self.assertEqual(
            self.client.patch(self.detail_url, {'title': 'x'}).status_code, 403)
        self.assertEqual(self.client.delete(self.detail_url).status_code, 403)

        self.client.force_authenticate(self.user)
        response = self.client.patch(self.detail_url, {'title': 'Changed'})
        self.assertEqual(response.data['title'], 'Changed')
        self.assertEqual(self.client.delete(self.detail_url).status_code, 204)
        self.assertFalse(Post.objects.exists())

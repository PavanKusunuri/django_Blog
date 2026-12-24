from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class AccountTests(TestCase):

    def test_sign_up_log_in_and_log_out(self):
        self.assertContains(self.client.get(reverse('signup')), 'Sign Up')
        response = self.client.post(reverse('signup'), {
            'username': 'newuser',
            'password1': 'a-Long-pass-123',
            'password2': 'a-Long-pass-123',
        })
        self.assertRedirects(response, reverse('login'))
        self.assertTrue(get_user_model().objects.filter(username='newuser').exists())

        response = self.client.post(reverse('login'), {
            'username': 'newuser',
            'password': 'a-Long-pass-123',
        }, follow=True)
        self.assertContains(response, 'Hi newuser!')

        response = self.client.post(reverse('logout'), follow=True)
        self.assertContains(response, 'Log In')
        self.assertNotContains(response, 'Hi newuser!')

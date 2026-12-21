from django.test import TestCase


class RootRedirectTests(TestCase):
    def test_root_redirects_to_aviary(self):
        response = self.client.get('/')

        self.assertRedirects(response, '/aviary/', fetch_redirect_response=False)

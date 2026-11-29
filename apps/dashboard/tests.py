"""
Tests for dashboard application.
"""
from django.test import SimpleTestCase, Client


class DashboardViewsTest(SimpleTestCase):
    def setUp(self):
        self.client = Client()

    def test_dashboard_login_redirect(self):
        response = self.client.get('/dashboard/')
        self.assertEqual(response.status_code, 302)

    def test_dashboard_resources_login_redirect(self):
        response = self.client.get('/dashboard/resources/')
        self.assertEqual(response.status_code, 302)

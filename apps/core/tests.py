"""
Tests for core application including homepage, about, error handlers, and contact page.
"""
from unittest.mock import patch
from django.test import SimpleTestCase, Client


class CoreViewsTest(SimpleTestCase):
    def setUp(self):
        self.client = Client()

    def test_home_page_status(self):
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)

    def test_about_page_requires_login(self):
        response = self.client.get('/about/')
        self.assertEqual(response.status_code, 302)
        self.assertIn('/accounts/login/', response.url)

    @patch('database.repositories.sessions.SessionRepository.get_session')
    @patch('database.repositories.users.UserRepository.find_by_id')
    def test_about_page_authenticated_access(self, mock_find_user, mock_get_sess):
        mock_get_sess.return_value = {'user_id': 'user123', 'expires_at': None}
        mock_find_user.return_value = {
            '_id': 'user123',
            'username': 'polarresearcher',
            'role': 'user',
        }
        self.client.cookies['polar_session'] = 'active-session-key'
        response = self.client.get('/about/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'About Polar Scope')

    def test_custom_404_handler(self):
        response = self.client.get('/nonexistent-polar-route-404/')
        self.assertEqual(response.status_code, 404)
        self.assertContains(response, 'Station Unreachable', status_code=404)

    def test_contact_page_get(self):
        response = self.client.get('/contact/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Contact Polar Scope')
        self.assertContains(response, 'Research Collaboration')
        self.assertContains(response, 'Repository &amp; Data Access')

    def test_contact_form_validation_errors(self):
        response = self.client.post('/contact/', {
            'name': '',
            'email': 'invalid-email',
            'subject': '',
            'message': 'short',
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Please enter your full name')
        self.assertContains(response, 'Please provide a valid email address')
        self.assertContains(response, 'Please provide a subject line')

    @patch('database.repositories.content.FeedbackRepository.create_submission', return_value='submission-id-123')
    def test_contact_form_successful_submission(self, mock_create):
        response = self.client.post('/contact/', {
            'name': 'Dr. Eleanor Vance',
            'email': 'scientist@polarportal.org',
            'organization': 'Polar Science Consortium',
            'category': 'collaboration',
            'subject': 'Svalbard Lidar Campaign Data Sharing',
            'message': 'We would like to coordinate telemetry data sharing with the Ny-Ålesund observatory.',
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Message Sent Successfully')
        self.assertTrue(mock_create.called)
        args, kwargs = mock_create.call_args
        self.assertEqual(kwargs['name'], 'Dr. Eleanor Vance')
        self.assertEqual(kwargs['email'], 'scientist@polarportal.org')
        self.assertEqual(kwargs['organization'], 'Polar Science Consortium')
        self.assertEqual(kwargs['category'], 'collaboration')

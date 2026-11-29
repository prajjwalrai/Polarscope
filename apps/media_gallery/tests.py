"""
Tests for media gallery application.
"""
from unittest.mock import patch
from django.test import SimpleTestCase, Client


class MediaGalleryViewsTest(SimpleTestCase):
    def setUp(self):
        self.client = Client()

    def test_media_guest_redirects_to_login(self):
        response = self.client.get('/media-archive/')
        self.assertEqual(response.status_code, 302)
        self.assertIn('/accounts/login/', response.url)

    @patch('database.repositories.sessions.SessionRepository.get_session')
    @patch('database.repositories.users.UserRepository.find_by_id')
    def test_media_archive_authenticated(self, mock_find_user, mock_get_sess):
        mock_get_sess.return_value = {'user_id': 'user123', 'expires_at': None}
        mock_find_user.return_value = {'_id': 'user123', 'username': 'testuser', 'role': 'user'}
        self.client.cookies['polar_session'] = 'active-session-key'
        response = self.client.get('/media-archive/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Expedition')

    @patch('database.repositories.sessions.SessionRepository.get_session')
    @patch('database.repositories.users.UserRepository.find_by_id')
    def test_media_archive_type_filter(self, mock_find_user, mock_get_sess):
        mock_get_sess.return_value = {'user_id': 'user123', 'expires_at': None}
        mock_find_user.return_value = {'_id': 'user123', 'username': 'testuser', 'role': 'user'}
        self.client.cookies['polar_session'] = 'active-session-key'
        response = self.client.get('/media-archive/?type=video')
        self.assertEqual(response.status_code, 200)

    @patch('database.repositories.sessions.SessionRepository.get_session')
    @patch('database.repositories.users.UserRepository.find_by_id')
    def test_media_detail_page(self, mock_find_user, mock_get_sess):
        mock_get_sess.return_value = {'user_id': 'user123', 'expires_at': None}
        mock_find_user.return_value = {'_id': 'user123', 'username': 'testuser', 'role': 'user'}
        self.client.cookies['polar_session'] = 'active-session-key'
        response = self.client.get('/media-archive/media_01/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Jakobshavn')

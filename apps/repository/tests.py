"""
Tests for repository application.
"""
from unittest.mock import patch
from django.test import SimpleTestCase, Client


class RepositoryViewsTest(SimpleTestCase):
    def setUp(self):
        self.client = Client()

    def test_repository_guest_redirects_to_login(self):
        response = self.client.get('/repository/')
        self.assertEqual(response.status_code, 302)
        self.assertIn('/accounts/login/', response.url)

    @patch('database.repositories.sessions.SessionRepository.get_session')
    @patch('database.repositories.users.UserRepository.find_by_id')
    def test_repository_list_authenticated(self, mock_find_user, mock_get_sess):
        mock_get_sess.return_value = {'user_id': 'user123', 'expires_at': None}
        mock_find_user.return_value = {'_id': 'user123', 'username': 'testuser', 'role': 'user'}
        self.client.cookies['polar_session'] = 'active-session-key'
        response = self.client.get('/repository/')
        self.assertEqual(response.status_code, 200)

    @patch('database.repositories.sessions.SessionRepository.get_session')
    @patch('database.repositories.users.UserRepository.find_by_id')
    def test_repository_search_filter(self, mock_find_user, mock_get_sess):
        mock_get_sess.return_value = {'user_id': 'user123', 'expires_at': None}
        mock_find_user.return_value = {'_id': 'user123', 'username': 'testuser', 'role': 'user'}
        self.client.cookies['polar_session'] = 'active-session-key'
        response = self.client.get('/repository/?q=arctic')
        self.assertEqual(response.status_code, 200)

    @patch('database.repositories.sessions.SessionRepository.get_session')
    @patch('database.repositories.users.UserRepository.find_by_id')
    @patch('apps.repository.views.CategoryRepository.all_sorted', return_value=[])
    @patch('apps.repository.views.ResourceRepository.count_published', return_value=1)
    @patch('apps.repository.views.ResourceRepository.published', return_value=[
        {
            'id': 'res-1',
            'title': 'Legacy Path Resource',
            'resource_type': 'dataset',
            'image': 'img/resources/ds-01-cryosat-ice.jpg',
        }
    ])
    def test_repository_normalizes_legacy_img_path(self, *_mocks):
        *_mock_list, mock_find_user, mock_get_sess = _mocks
        mock_get_sess.return_value = {'user_id': 'user123', 'expires_at': None}
        mock_find_user.return_value = {'_id': 'user123', 'username': 'testuser', 'role': 'user'}
        self.client.cookies['polar_session'] = 'active-session-key'
        response = self.client.get('/repository/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, '/static/images/resources/ds-01-cryosat-ice.jpg')
        self.assertNotContains(response, '/static/img/resources/ds-01-cryosat-ice.jpg')

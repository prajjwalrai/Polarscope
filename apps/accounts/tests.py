"""
Tests for accounts application.
"""
from unittest.mock import patch
from django.test import SimpleTestCase, Client


class AccountsViewsTest(SimpleTestCase):
    def setUp(self):
        self.client = Client()

    def test_login_page_renders(self):
        response = self.client.get('/accounts/login/')
        self.assertEqual(response.status_code, 200)

    def test_register_page_renders(self):
        response = self.client.get('/accounts/register/')
        self.assertEqual(response.status_code, 200)

    def test_profile_requires_login(self):
        response = self.client.get('/accounts/profile/')
        self.assertEqual(response.status_code, 302)

    def test_bookmarks_requires_login(self):
        response = self.client.get('/accounts/bookmarks/')
        self.assertEqual(response.status_code, 302)

    @patch('apps.accounts.views.SessionRepository.create_session', return_value='test-session-key')
    @patch('apps.accounts.views.UserRepository.authenticate', return_value={'_id': 'user123', 'username': 'testuser'})
    def test_login_with_username_or_email(self, mock_auth, mock_session):
        response = self.client.post('/accounts/login/', {'email': 'testuser', 'password': 'password123'})
        self.assertEqual(response.status_code, 302)
        mock_auth.assert_called_once_with('testuser', 'password123')

    @patch('apps.accounts.views.BookmarkRepository.user_bookmarks', return_value=[])
    @patch('apps.accounts.views.UserRepository.update_by_id', return_value=True)
    @patch('database.repositories.sessions.SessionRepository.get_session')
    @patch('database.repositories.users.UserRepository.find_by_id')
    def test_profile_page_displays_current_day_and_time(self, mock_find_user, mock_get_sess, mock_update, mock_bookmarks):
        mock_get_sess.return_value = {'user_id': 'user123', 'expires_at': None}
        mock_find_user.return_value = {
            '_id': 'user123',
            'username': 'newscientist',
            'display_name': 'New Scientist',
            'email': 'scientist@polarscope.org',
            'role': 'user',
            'created_at': None,
        }
        self.client.cookies['polar_session'] = 'mock-session-cookie'
        response = self.client.get('/accounts/profile/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Current Visit')
        self.assertContains(response, 'Active Session')
        self.assertTrue(mock_update.called)

    @patch('apps.accounts.views.BookmarkRepository.user_bookmarks', return_value=[])
    @patch('apps.accounts.views.UserRepository.update_by_id', return_value=True)
    @patch('database.repositories.sessions.SessionRepository.get_session')
    @patch('database.repositories.users.UserRepository.find_by_id')
    def test_profile_avatar_upload(self, mock_find_user, mock_get_sess, mock_update, mock_bookmarks):
        from django.core.files.uploadedfile import SimpleUploadedFile
        mock_get_sess.return_value = {'user_id': 'user123', 'expires_at': None}
        mock_find_user.return_value = {
            '_id': 'user123',
            'username': 'james',
            'display_name': 'James',
            'email': 'james123@gmail.com',
            'role': 'user',
        }
        self.client.cookies['polar_session'] = 'mock-session-cookie'
        # 1x1 transparent PNG file
        png_data = b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x06\x00\x00\x00\x1f\x15c4\x00\x00\x00\rIDATx\x9cc`\x00\x00\x00\x02\x00\x01H\xaf\xa4q\x00\x00\x00\x00IEND\xaeB`\x82'
        avatar_file = SimpleUploadedFile('my_avatar.png', png_data, content_type='image/png')
        
        response = self.client.post('/accounts/profile/', {
            'display_name': 'James Vance',
            'avatar': avatar_file,
        })
        self.assertEqual(response.status_code, 200)
        self.assertTrue(mock_update.called)
        # Find the call with update_fields containing avatar_url
        avatar_update_call = None
        for call in mock_update.call_args_list:
            if 'avatar_url' in call[0][1]:
                avatar_update_call = call
                break
        self.assertIsNotNone(avatar_update_call)
        self.assertEqual(avatar_update_call[0][0], 'user123')
        self.assertEqual(avatar_update_call[0][1]['display_name'], 'James Vance')
        self.assertTrue(avatar_update_call[0][1]['avatar_url'].endswith('.png'))

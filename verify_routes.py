import unittest
from app import app, get_db

class TestRoutes(unittest.TestCase):
    def setUp(self):
        app.config['TESTING'] = True
        app.config['WTF_CSRF_ENABLED'] = False
        self.app = app.test_client()
        with app.app_context():
            # Initialize a temp in-memory db for testing if needed, 
            # but for route check we can just use the existing one or mock.
            # Here we just check if pages load.
            pass

    def test_home(self):
        response = self.app.get('/')
        self.assertEqual(response.status_code, 200)

    def test_login_page(self):
        response = self.app.get('/auth/login')
        self.assertEqual(response.status_code, 200)

    def test_register_page(self):
        response = self.app.get('/auth/register')
        self.assertEqual(response.status_code, 200)

    def test_goa_discussion(self):
        response = self.app.get('/goa')
        self.assertEqual(response.status_code, 200)

if __name__ == '__main__':
    unittest.main()

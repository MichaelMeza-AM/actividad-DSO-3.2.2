import unittest
from app import app

class TestApp(unittest.TestCase):
    def test_hello(self):
        response = app.test_client().get('/hello?name=TEST')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Hello, TEST!', response.data)

if __name__ == '__main__':
    unittest.main()

import unittest
from urls import make_url

class T(unittest.TestCase):
    def test_accents_transliterated(self):
        self.assertEqual(make_url("Café Olé"), "/posts/cafe-ole")
    def test_ampersand(self):
        self.assertEqual(make_url("Fish & Chips"), "/posts/fish-and-chips")
    def test_plain(self):
        self.assertEqual(make_url("Hello, World!"), "/posts/hello-world")

if __name__ == "__main__":
    unittest.main()

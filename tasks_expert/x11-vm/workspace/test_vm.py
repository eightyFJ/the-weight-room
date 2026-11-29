import unittest
from vm import run


class Examples(unittest.TestCase):
    def test_add(self):
        self.assertEqual(run("PUSH 2\nPUSH 3\nADD\nOUT\n"), {"out": [5], "error": None})

    def test_loop(self):
        src = "PUSH 3\nloop: DUP\nJZ done\nDUP\nOUT\nPUSH 1\nSUB\nJMP loop\ndone: HALT\n"
        self.assertEqual(run(src), {"out": [3, 2, 1], "error": None})

    def test_div_zero(self):
        self.assertEqual(run("PUSH 5\nOUT\nPUSH 0\nDIV\n"), {"out": [5], "error": "line 4: stack underflow"})


if __name__ == "__main__":
    unittest.main()

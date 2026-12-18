"""Lancer python3 test_intro_v10.py dans le dossier digicam."""
import hashlib
import unittest

import numpy as np
import y2k_intro as intro


class CanonV10(unittest.TestCase):
    def test_master(self):
        self.assertEqual(hashlib.sha256(intro.MASTER.read_bytes()).hexdigest(),
                         "5002683902e09c837986fd779214d312dfd0dc18e02965cb8eb0eda64fdb60d6")
        duration, frame, audio = intro.build_intro(1440, 1080, 50)
        self.assertEqual(duration, 9.6)
        self.assertEqual(audio.shape, (460800, 2))
        for i in range(480):
            self.assertEqual(frame(i / 50).shape, (1080, 1440, 3))
        self.assertGreater(frame(9.58).mean(), 250)
        self.assertLess(frame(0).mean(), 5)

    def test_short(self):
        _, frame, _ = intro.build_intro(360, 640, 30)
        logo = frame(7.5)
        self.assertEqual(logo.shape, (640, 360, 3))
        frame(0)
        np.testing.assert_array_equal(frame(7.5), logo)


if __name__ == "__main__":
    unittest.main()

"""Contrôles de l’outro commune avec des images de test et du silence."""
import unittest
import numpy as np
import y2k_fin as fin


class Signal(unittest.TestCase):
    def test_formats(self):
        for w,h,fps in [(1440,1080,50),(640,480,25),(360,640,30)]:
            last=np.zeros((h,w,3),np.uint8)
            last[:, :w//2]=[177,60,35]
            frames=fin.fin_frames(last,w,h,fps)
            self.assertEqual(len(frames),round(3.8*fps))
            np.testing.assert_array_equal(frames[round(.7*fps)],last)
            self.assertEqual(frames[round(2.4*fps)].shape,last.shape)
            self.assertGreater(frames[round(2.4*fps)].std(),30)
            self.assertFalse(frames[-1].any())

    def test_sound(self):
        for shape in [(144000,), (144000,2)]:
            a=np.zeros(shape)
            b=fin.end_audio(a,48000,1.)
            self.assertEqual(b.shape,(230400,)+shape[1:])
            np.testing.assert_array_equal(a[:48000],b[:48000])
            self.assertFalse(b[-4800:].any())

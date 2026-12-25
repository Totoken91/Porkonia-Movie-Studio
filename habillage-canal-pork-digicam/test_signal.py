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
            self.assertEqual(len(frames),round(6.2*fps))
            np.testing.assert_array_equal(frames[round(.7*fps)],last)
            self.assertEqual(frames[round(2.4*fps)].shape,last.shape)
            active_height=min(h,round(w*3/4))
            top=(h-active_height)//2
            self.assertGreater(frames[round(2.4*fps)][top:top+active_height].std(),30)
            self.assertFalse(frames[-1].any())

    def test_sound(self):
        for shape in [(144000,), (144000,2)]:
            a=np.zeros(shape)
            b=fin.end_audio(a,48000,1.)
            self.assertEqual(b.shape,(345600,)+shape[1:])
            np.testing.assert_array_equal(a[:48000],b[:48000])
            self.assertFalse(b[-4800:].any())

    def test_noir_apres_extinction(self):
        frames=fin.fin_frames(np.full((480,640,3),110,np.uint8),640,480,25)
        self.assertGreater(frames[100].std(),30)
        self.assertFalse(frames[150].any())

    def test_titre_sans_mention(self):
        import casa_titre
        image=np.zeros((576,768,3),np.uint8)
        noms="Avril Lavigne · Sofiane Douzi · Freaky Kenny"
        self.assertIsNone(casa_titre.layers(noms,"")[-1])
        casa_titre.titre(image,2,.35,5.9,[],noms,"")
        self.assertGreater(image.max(),200)


if __name__ == "__main__":
    unittest.main()

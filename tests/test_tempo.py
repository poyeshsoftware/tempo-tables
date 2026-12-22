import unittest, csv, math
from tempo import endgame, race, distribution, _index

class TestTempo(unittest.TestCase):
    def test_illegal(self):
        for board in ([],[0]*6,[16,0,0,0,0,0],[1.5]*6,[-1,2,0,0,0,0]):
            with self.assertRaises(ValueError): distribution(board)
        for args in [('e2','e8','e4'),('f4','e7','f5'),('e5','e5','e7'),('i1','a3','b7')]:
            with self.assertRaises(ValueError): endgame(*args)
        self.assertEqual(endgame('a1','d4','e5'),{'white_first':'illegal','black_first':'draw'})
    def test_opposition(self):
        self.assertEqual(endgame('e5','e4','e7'),{'white_first':'draw','black_first':'win'})
    def test_symmetric(self):
        a=[3,0,0,0,0,0]
        self.assertAlmostEqual(distribution(a)[0],1/6)
        self.assertAlmostEqual(race(a,a)['tempo'],26/36)
        self.assertAlmostEqual(race(a,a)['a_first'],31/36)
    def test_all(self):
        keys=list(_index()[1])
        self.assertEqual(len(keys),54263)
        for i,k in enumerate(keys):
            a=[(k>>(4*j))&15 for j in range(6)]
            b=[(keys[-1-i]>>(4*j))&15 for j in range(6)]
            self.assertAlmostEqual(math.fsum(distribution(a)),1,places=12)
            r=race(a,b)
            self.assertAlmostEqual(r['a_first']+race(b,a)['b_first'],1,places=12)
            self.assertAlmostEqual(r['a_first']-r['b_first'],r['tempo'],places=12)

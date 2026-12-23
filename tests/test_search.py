import unittest
from routelab.search import ALGORITHMS, generate, search

class SearchTests(unittest.TestCase):
    def test_weighted_detour(self):
        grid=[[1,9,1],[1,1,1]]
        self.assertEqual(search(grid,0,2,'bfs').cost,10)
        for a in ('astar','dijkstra'):
            self.assertEqual(search(grid,0,2,a).cost,4)
    def test_unreachable(self):
        for a in ALGORITHMS:
            r=search([[1,0,1]],0,2,a)
            self.assertEqual(r.path,[])
            self.assertIsNone(r.cost)
    def test_same_endpoint(self):
        for a in ALGORITHMS:
            self.assertEqual(search([[1]],0,0,a).path,[0])
            self.assertEqual(search([[1]],0,0,a).cost,0)
    def test_unweighted_agreement(self):
        for seed in range(30):
            grid,s,g=generate(seed=seed,weighted=False)
            self.assertEqual(len({search(grid,s,g,a).cost for a in ALGORITHMS}),1)
    def test_weighted_agreement_and_path_validity(self):
        for seed in range(50):
            grid,s,g=generate(seed=seed)
            d=search(grid,s,g,'dijkstra'); a=search(grid,s,g,'astar')
            self.assertEqual(d.cost,a.cost)
            for r in (d,a):
                if not r.path: continue
                self.assertEqual((r.path[0],r.path[-1]),(s,g))
                cols=len(grid[0])
                self.assertEqual(r.cost,sum(grid[n//cols][n%cols] for n in r.path[1:]))
                for x,y in zip(r.path,r.path[1:]):
                    self.assertEqual(abs(x//cols-y//cols)+abs(x%cols-y%cols),1)
                    self.assertGreater(grid[y//cols][y%cols],0)
    def test_invalid_input(self):
        for grid,s,g,a in [([[1],[1,2]],0,1,'bfs'),([[0,1]],0,1,'bfs'),([[1]],0,0,'invalid'),([[True]],0,0,'astar'),([[1]],-1,0,'bfs')]:
            with self.assertRaises(ValueError): search(grid,s,g,a)
    def test_seed(self):
        self.assertEqual(generate(seed=5),generate(seed=5))
        self.assertNotEqual(generate(seed=5),generate(seed=6))

if __name__=='__main__': unittest.main()

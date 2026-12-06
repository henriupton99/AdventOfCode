import argparse
import re
import networkx as nx

class Solution:
  filename_real_input = 'real_input.txt'
  filename_test_input = 'test_input.txt'
  
  anchors_test = {1: (11, 20), 2: (10, 22), 3: (12, 20)}
  anchors_real = {1: (47, 30), 2: (29, 59), 3: (56, 35)}
  target_test = 7
  target_real = 2026
 
  ORIENTATIONS = [
    lambda r, c: ( r,  c), lambda r, c: ( r, -c),
    lambda r, c: (-r,  c), lambda r, c: (-r, -c),
    lambda r, c: ( c,  r), lambda r, c: ( c, -r),
    lambda r, c: (-c,  r), lambda r, c: (-c, -r),
  ]
 
  @staticmethod
  def get_nums(string: str) -> list[int]:
    return list(map(int, re.findall(r'[-+]?\d+', string)))
 
  def __init__(self, test=False):
    self.test = test
    self.filename = self.filename_test_input if test else self.filename_real_input
    self.file = open(self.filename,'r').read()
    self.lines = [self.get_nums(line.replace("-"," ")) for line in self.file.splitlines()]
    self.G = nx.Graph()
    for line in self.lines:
      parent, nodes = line[0], line[1:]
      self.G.add_edges_from([(parent,node) for node in nodes])
 
  def part1(self):
    return nx.center(self.G)[0]
 
  def grid_coords(self) -> dict[int, tuple[int, int]]:
    n = round(self.G.number_of_nodes() ** 0.5)
    corners = [v for v, d in self.G.degree() if d == 2]
    a = corners[0]
    dist_a = nx.single_source_shortest_path_length(self.G, a)
    b = next(v for v in corners if dist_a[v] == n - 1)
    dist_b = nx.single_source_shortest_path_length(self.G, b)
    return {
      v: ((dist_a[v] + dist_b[v] - (n - 1)) // 2,
          (dist_a[v] - dist_b[v] + (n - 1)) // 2)
      for v in self.G.nodes
    }
 
  def part2(self):
    anchors = self.anchors_test if self.test else self.anchors_real
    target = self.target_test if self.test else self.target_real
    coords = self.grid_coords()
 
    for orient in self.ORIENTATIONS:
      x1, y1 = orient(*coords[1])
      tx, ty = anchors[1][0] - x1, anchors[1][1] - y1
      place = lambda v: (orient(*coords[v])[0] + tx, orient(*coords[v])[1] + ty)
      if all(place(v) == pos for v, pos in anchors.items()):
        x, y = place(target)
        return f"{x},{y}"

if __name__ == '__main__':
  parser = argparse.ArgumentParser('Solution file')
  parser.add_argument('-part', required=True, type=int, help='Part (1/2)')
  parser.add_argument('-test', required=True, type=str, help='Test mode (True/False)')
  args = parser.parse_args()
  test = True if args.test in ['True','true'] else False
  solution = Solution(test=test)
  result = solution.part1() if args.part == 1 else solution.part2()

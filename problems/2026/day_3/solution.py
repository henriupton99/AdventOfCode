import argparse
import re

class Solution:
  filename_real_input = 'real_input.txt'
  filename_test_input = 'test_input.txt'
  
  @staticmethod
  def get_nums(string: str) -> list[int]:
    return list(map(int, re.findall(r'[-+]?\d+', string)))
  
  def __init__(self, test=False):
    self.filename = self.filename_test_input if test else self.filename_real_input
    self.file = open(self.filename,'r').read()
    self.m = [list(l) for l in self.file.splitlines()]
    self.n_rows, self.n_cols = len(self.m), len(self.m[0])
    
  def part1(self):
    res = 0
    for i in range(self.n_rows):
      for j in range(self.n_cols):
        c = min(self.n_rows-i, self.n_cols-j)
        for k in range(1,c):
          if all([self.m[i_][j_]=="#" for (i_,j_) in [(i,j),(i,j+k),(i+k,j),(i+k,j+k)]]):
            res += 1
    return res
        
  def part2(self):
    trees = [(i, j) for i in range(self.n_rows) for j in range(self.n_cols)
             if self.m[i][j] == "#"]
    tree_set = set(trees)
    res = 0
    for (r1, c1) in trees:
      for (r2, c2) in trees:
        dr, dc = r2 - r1, c2 - c1
        if dc < 1 or dr < 0:
          continue
        if (r1 + dc, c1 - dr) in tree_set and (r2 + dc, c2 - dr) in tree_set:
          res += 1
    return res
  
if __name__ == '__main__':
  parser = argparse.ArgumentParser('Solution file')
  parser.add_argument('-part', required=True, type=int, help='Part (1/2)')
  parser.add_argument('-test', required=True, type=str, help='Test mode (True/False)')
  args = parser.parse_args()
  test = True if args.test in ['True','true'] else False
  solution = Solution(test=test)
  result = solution.part1() if args.part == 1 else solution.part2()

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
    self.lines = self.file.splitlines()

  @staticmethod
  def solve(line):
      n = len(line)
      for p in range(1,n+1):
          ok = True
          for r in range(p):
              colors = {line[i] for i in range(r,n,p)} - {"?"}
              if len(colors) > 1:
                  ok = False
                  break
          if ok:
              return p
    
  def part1(self):
    res = 0
    for line in self.lines:
      res += self.solve(line)
    return res
      
  def part2(self):
    big_line = "".join(self.lines)
    return self.solve(big_line)
  
if __name__ == '__main__':
  parser = argparse.ArgumentParser('Solution file')
  parser.add_argument('-part', required=True, type=int, help='Part (1/2)')
  parser.add_argument('-test', required=True, type=str, help='Test mode (True/False)')
  args = parser.parse_args()
  test = True if args.test in ['True','true'] else False
  solution = Solution(test=test)
  result = solution.part1() if args.part == 1 else solution.part2()

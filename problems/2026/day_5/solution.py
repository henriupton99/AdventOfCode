import argparse
import re

class Solution:
  filename_real_input = 'real_input.txt'
  filename_test_input = 'test_input.txt'
  
  @staticmethod
  def get_nums(string: str) -> list[int]:
    return list(map(int, re.findall(r'[-+]?\d+', string)))
  
  @staticmethod
  def apply_cmd(cmd, x, max_n_digits=None):
      if cmd.startswith("*"):
          res = x * int(cmd[1:])
      elif cmd.startswith("/"):
          res = x // int(cmd[1:])
      elif "->" in cmd:
          a, b = cmd.split("->")
          res = int(str(x).replace(a, b))
      elif cmd == "oct":
          res = int(oct(x)[2:])
      elif cmd == "bksp":
          s = str(x)
          res = 0 if len(s) == 1 else int(s[:-1])
      else:
          res = int(cmd) if x == 0 else int(str(x) + cmd)
      if max_n_digits is not None and len(str(res)) > max_n_digits:
          return x
      return res
  
  def __init__(self, test=False):
    self.filename = self.filename_test_input if test else self.filename_real_input
    self.line = open(self.filename,'r').read().replace('[','').replace(']','')
    self.cmds = self.line.split(" ")
    
  def part1(self):
    points = [0]
    for _ in range(3):
      tmp_points = []
      for cmd in self.cmds:
        for p in points:
          res = self.apply_cmd(cmd, p)
          tmp_points.append(res)
      points = tmp_points
    return sum(set(points))
  
  def part2(self):
    reached = {0}
    frontier = {0}
    while frontier:
      new = {self.apply_cmd(cmd, p, max_n_digits=4) for cmd in self.cmds for p in frontier}
      frontier = new - reached
      reached |= frontier
    return sum(reached)
  
if __name__ == '__main__':
  parser = argparse.ArgumentParser('Solution file')
  parser.add_argument('-part', required=True, type=int, help='Part (1/2)')
  parser.add_argument('-test', required=True, type=str, help='Test mode (True/False)')
  args = parser.parse_args()
  test = True if args.test in ['True','true'] else False
  solution = Solution(test=test)
  result = solution.part1() if args.part == 1 else solution.part2()

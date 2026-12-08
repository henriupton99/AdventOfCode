import argparse
import re
from copy import deepcopy
from math import isqrt

class Solution:
  filename_real_input = 'real_input.txt'
  filename_test_input = 'test_input.txt'
  
  @staticmethod
  def get_nums(string: str) -> list[int]:
    return list(map(int, re.findall(r'[-+]?\d+', string)))
  
  def __init__(self, test=False):
    self.filename = self.filename_test_input if test else self.filename_real_input
    self.file = open(self.filename,'r').read()
    self.lines = [l.split(":")[-1].replace(" ","") for l in self.file.splitlines()]
    self.seed = self.lines[0]
    self.password_start = int(self.lines[1])-1
    self.password_length = int(self.lines[2])
    self.password = deepcopy(self.seed)
    
  def part1(self):
    n_iter = 0
    while len(self.password) < self.password_length + self.password_start:
      string = list(self.password[n_iter:2*n_iter+1])
      self.password += "".join(reversed(string))
      n_iter += 1
    return self.password[self.password_start:self.password_start+self.password_length]

  def part2(self):
      start, length = self.password_start + 100000000000000, self.password_length
      pw, n_iter = self.password, 0
      while len(pw) < 3 * isqrt(start) + 100:
          pw += pw[n_iter:2*n_iter+1][::-1]
          n_iter += 1
      L = len(pw)
      while L + n_iter + 1 <= start:
          L += n_iter + 1
          n_iter += 1
      res = []
      for i in range(start, start + length):
          if i < len(pw):
              res.append(pw[i])
              continue
          while i >= L + n_iter + 1:
              L += n_iter+ 1
              n_iter+= 1
          res.append(pw[2*n_iter - (i - L)])
      return "".join(res)
  
if __name__ == '__main__':
  parser = argparse.ArgumentParser('Solution file')
  parser.add_argument('-part', required=True, type=int, help='Part (1/2)')
  parser.add_argument('-test', required=True, type=str, help='Test mode (True/False)')
  args = parser.parse_args()
  test = True if args.test in ['True','true'] else False
  solution = Solution(test=test)
  result = solution.part1() if args.part == 1 else solution.part2()

import argparse
import re
import numpy as np
from copy import deepcopy

class Solution:
  filename_real_input = 'real_input.txt'
  filename_test_input = 'test_input.txt'
  indexes = {"r":0, "o":1, "y":2, "g":3, "b":4, "v":5}
  
  def get_distance(self, current_item, next_item):
    if current_item == next_item:
      return 6
    idx_current = self.indexes[current_item]
    idx_next = self.indexes[next_item]
    return (idx_next-idx_current)%6

  def compute_total_distance(self, program):
    res = 0
    for i in range(len(program)-1):
      current_item = program[i]
      next_item = program[i+1]
      if current_item == "\n":
        break
      dist = self.get_distance(current_item, next_item)
      res += dist
    return res
  
  @staticmethod
  def get_nums(string: str) -> list[int]:
    return list(map(int, re.findall(r'[-+]?\d+', string)))
  
  def __init__(self, test=False):
    self.filename = self.filename_test_input if test else self.filename_real_input
    self.program = list(open(self.filename,'r').read().replace("\n",""))
    self.program = ['r'] + self.program
    
  def part1(self):
    return self.compute_total_distance(self.program)
  
  def part2(self):
    new_prog = list()
    old_prog = deepcopy(self.program)
    current_item = "r"
    while len(old_prog) >0:
      distances = [self.get_distance(current_item, item) for item in old_prog]
      idx = np.argmax(distances)
      item = old_prog.pop(idx)
      new_prog.append(item)
    return self.compute_total_distance(new_prog)
      
  
if __name__ == '__main__':
  parser = argparse.ArgumentParser('Solution file')
  parser.add_argument('-part', required=True, type=int, help='Part (1/2)')
  parser.add_argument('-test', required=True, type=str, help='Test mode (True/False)')
  args = parser.parse_args()
  test = True if args.test in ['True','true'] else False
  solution = Solution(test=test)
  result = solution.part1() if args.part == 1 else solution.part2()

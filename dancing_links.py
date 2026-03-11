#!/usr/bin/env python3
"""Dancing Links (DLX) — Knuth's Algorithm X for exact cover problems.

One file. Zero deps. Does one thing well.

Solves exact cover via doubly-linked circular lists with O(1) cover/uncover.
Applications: Sudoku, pentomino tiling, N-queens, set packing.
"""
import sys

class Node:
    __slots__ = ('left', 'right', 'up', 'down', 'column', 'row_id')
    def __init__(self):
        self.left = self.right = self.up = self.down = self
        self.column = None
        self.row_id = -1

class ColumnHeader(Node):
    __slots__ = ('size', 'name')
    def __init__(self, name):
        super().__init__()
        self.size = 0
        self.name = name
        self.column = self

class DLX:
    def __init__(self, columns):
        self.header = Node()
        self.columns = []
        prev = self.header
        for i, name in enumerate(columns):
            col = ColumnHeader(name)
            col.left = prev
            prev.right = col
            self.columns.append(col)
            prev = col
        prev.right = self.header
        self.header.left = prev
        self.solutions = []

    def add_row(self, row_id, col_indices):
        first = None
        for ci in col_indices:
            col = self.columns[ci]
            node = Node()
            node.row_id = row_id
            node.column = col
            node.up = col.up
            node.down = col
            col.up.down = node
            col.up = node
            col.size += 1
            if first is None:
                first = node
                node.left = node.right = node
            else:
                node.left = first.left
                node.right = first
                first.left.right = node
                first.left = node

    def _cover(self, col):
        col.right.left = col.left
        col.left.right = col.right
        r = col.down
        while r is not col:
            j = r.right
            while j is not r:
                j.down.up = j.up
                j.up.down = j.down
                j.column.size -= 1
                j = j.right
            r = r.down

    def _uncover(self, col):
        r = col.up
        while r is not col:
            j = r.left
            while j is not r:
                j.column.size += 1
                j.down.up = j
                j.up.down = j
                j = j.left
            r = r.up
        col.right.left = col
        col.left.right = col

    def solve(self, solution=None, max_solutions=1):
        if solution is None:
            solution = []
        if self.header.right is self.header:
            self.solutions.append(list(solution))
            return len(self.solutions) >= max_solutions
        # Choose column with minimum size (MRV heuristic)
        min_col = None
        c = self.header.right
        while c is not self.header:
            if min_col is None or c.size < min_col.size:
                min_col = c
            c = c.right
        if min_col.size == 0:
            return False
        self._cover(min_col)
        r = min_col.down
        while r is not min_col:
            solution.append(r.row_id)
            j = r.right
            while j is not r:
                self._cover(j.column)
                j = j.right
            if self.solve(solution, max_solutions):
                return True
            solution.pop()
            j = r.left
            while j is not r:
                self._uncover(j.column)
                j = j.left
            r = r.down
        self._uncover(min_col)
        return False


def solve_sudoku(grid):
    """Solve a 9x9 Sudoku puzzle using DLX."""
    cols = []
    # 4 constraint types: cell, row-digit, col-digit, box-digit
    for i in range(9):
        for j in range(9):
            cols.append(f"R{i}C{j}")
    for i in range(9):
        for d in range(9):
            cols.append(f"R{i}#{d+1}")
    for j in range(9):
        for d in range(9):
            cols.append(f"C{j}#{d+1}")
    for b in range(9):
        for d in range(9):
            cols.append(f"B{b}#{d+1}")

    dlx = DLX(cols)
    row_map = {}
    rid = 0
    for i in range(9):
        for j in range(9):
            b = (i // 3) * 3 + j // 3
            digits = [grid[i][j]] if grid[i][j] != 0 else range(1, 10)
            for d in digits:
                ci = [
                    i * 9 + j,
                    81 + i * 9 + (d - 1),
                    162 + j * 9 + (d - 1),
                    243 + b * 9 + (d - 1),
                ]
                dlx.add_row(rid, ci)
                row_map[rid] = (i, j, d)
                rid += 1

    dlx.solve(max_solutions=1)
    if dlx.solutions:
        result = [row[:] for row in grid]
        for rid in dlx.solutions[0]:
            i, j, d = row_map[rid]
            result[i][j] = d
        return result
    return None


def main():
    # Demo: exact cover
    print("=== Exact Cover ===")
    dlx = DLX(["A", "B", "C", "D", "E", "F", "G"])
    rows = [[0,3,6],[0,3],[3,4,6],[2,4,5],[1,2,5,6],[1,6]]
    for i, r in enumerate(rows):
        dlx.add_row(i, r)
    dlx.solve(max_solutions=10)
    print(f"Found {len(dlx.solutions)} solution(s): {dlx.solutions}")

    # Demo: Sudoku
    print("\n=== Sudoku ===")
    puzzle = [
        [5,3,0,0,7,0,0,0,0],
        [6,0,0,1,9,5,0,0,0],
        [0,9,8,0,0,0,0,6,0],
        [8,0,0,0,6,0,0,0,3],
        [4,0,0,8,0,3,0,0,1],
        [7,0,0,0,2,0,0,0,6],
        [0,6,0,0,0,0,2,8,0],
        [0,0,0,4,1,9,0,0,5],
        [0,0,0,0,8,0,0,7,9],
    ]
    sol = solve_sudoku(puzzle)
    if sol:
        for row in sol:
            print(" ".join(str(d) for d in row))
        print("✓ Solved")

if __name__ == "__main__":
    main()

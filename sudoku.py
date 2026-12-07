sudoku = [
    [5, 3, 0, 0, 7, 0, 0, 0, 0],
    [6, 0, 0, 1, 9, 5, 0, 0, 0],
    [0, 9, 8, 0, 0, 0, 0, 6, 0],
    [8, 0, 0, 0, 6, 0, 0, 0, 3],
    [4, 0, 0, 8, 0, 3, 0, 0, 1],
    [7, 0, 0, 0, 2, 0, 0, 0, 6],
    [0, 6, 0, 0, 0, 0, 2, 8, 0],
    [0, 0, 0, 4, 1, 9, 0, 0, 5],
    [0, 0, 0, 0, 8, 0, 0, 7, 9]
]


def show_sudoku(sudoku):
    for row_index, row in enumerate(sudoku):

        if row_index in [3, 6]:
            print("------+-------+------")
        for column, number in enumerate(row):

            if column in [3, 6]:
                print("| ", end="")

            print(number, end=" ")
        print()


def is_valid(sudoku, row, column, number):
    """Check whether a number can be placed in an empty cell."""
    if number in sudoku[row]:
        return False

    for i in range(9):
        if sudoku[i][column] == number:
            return False

    start_row = (row // 3) * 3
    start_column = (column // 3) * 3

    for i in range(start_row, start_row + 3):
        for j in range(start_column, start_column + 3):
            if sudoku[i][j] == number:
                return False

    return True


def find_empty_field(sudoku):
    for row in range(9):
        for column in range(9):
            if sudoku[row][column] == 0:
                return row, column

    return None


def solve_sudoku(sudoku):
    empty_field = find_empty_field(sudoku)

    if empty_field is None:
        return True

    row, column = empty_field

    for number in range(1, 10):

        if is_valid(sudoku, row, column, number):
            sudoku[row][column] = number

            if solve_sudoku(sudoku):
                return True

            sudoku[row][column] = 0

    return False


def count_solutions(board, limit=2):
    """Count solutions using backtracking, stopping at the given limit."""
    if limit <= 0:
        return 0
    
    empty_cell = find_empty_field(board)

    if empty_cell is None:
        return 1

    row, column = empty_cell
    solutions = 0

    for number in range(1, 10):
        if is_valid(board, row, column, number):
            board[row][column] = number

            solutions += count_solutions(board, limit - solutions)

            board[row][column] = 0

            if solutions >= limit:
                return solutions

    return solutions

if __name__ == "__main__":
    print("Sudoku before:")
    show_sudoku(sudoku)

    print("Number of solutions:", count_solutions(sudoku))

    if solve_sudoku(sudoku):
        print("\nSudoku solved:")
        show_sudoku(sudoku)
    else:
        print("No solution found!")
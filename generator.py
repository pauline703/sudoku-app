import random

from sudoku import is_valid, find_empty_field, count_solutions


def generate_complete_sudoku():
    playing_field = [[0 for _ in range(9)] for _ in range(9)]

    def fill_fields():
        empty_field = find_empty_field(playing_field)
        
        if empty_field is None:
            return True
        
        row, column = empty_field
        numbers = list(range(1, 10))
        random.shuffle(numbers)

        for number in numbers:
            if is_valid(playing_field, row, column, number):
                playing_field[row][column] = number
                
                if fill_fields():
                    return True
                
                playing_field[row][column] = 0
        
        return False
    
    if not fill_fields():
        raise RuntimeError("Could not generate complete Sudoku.")
    
    return playing_field


def generate_puzzle(empty_cells=40, max_attempts=20):
    """Generate a Sudoku puzzle with a unique solution."""
    for _ in range(max_attempts):
        board = generate_complete_sudoku()
        
        positions = [(row, col) for row in range(9) for col in range(9)]
        random.shuffle(positions)
        
        removed = 0

        for row, col in positions:
            if removed >= empty_cells:
                break
            
            original_number = board[row][col]
            board[row][col] = 0

            if count_solutions(board) == 1:
                removed += 1
            else:
                board[row][col] = original_number

        if removed == empty_cells:
            return board
    
    raise RuntimeError(
        f"Could not generate a puzzle with {empty_cells} empty cells "
        f"after {max_attempts} attempts."
    )


if __name__ == "__main__":
    from sudoku import show_sudoku
    
    new_puzzle = generate_puzzle(empty_cells=55)
    
    print("Generated Sudoku:")
    show_sudoku(new_puzzle)
    
    empty_count = sum(row.count(0) for row in new_puzzle)
    
    print("Empty cells:", empty_count)
    print("Number of solutions:", count_solutions(new_puzzle))
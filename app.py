import copy
import os
import random
import sys
import time

from flask import Flask, render_template, request, session, redirect, url_for, jsonify
from sudoku import solve_sudoku
from generator import generate_puzzle


if getattr(sys, "frozen", False):
    base_path = sys._MEIPASS
else:
    base_path = os.path.dirname(os.path.abspath(__file__))

app = Flask(
    __name__,
    template_folder=os.path.join(base_path, "templates"),
    static_folder=os.path.join(base_path, "static")
)

app.secret_key = os.environ.get(
    "SECRET_KEY", 
    "sudoku-local-development-key"
)

LEVELS = {
    "easy": 35,
    "medium": 45,
    "hard": 50,
    "expert": 55
}


def create_new_game(difficulty="medium"):
    if difficulty not in LEVELS:
        difficulty = "medium"

    puzzle = generate_puzzle(empty_cells=LEVELS[difficulty])

    solution = copy.deepcopy(puzzle)

    if not solve_sudoku(solution):
        raise RuntimeError("Could not solve the generated puzzle.")

    session["puzzle"] = puzzle
    session["current_board"] = [row.copy() for row in puzzle]
    session["solution"] = solution
    session["difficulty"] = difficulty
    session["start_time"] = time.time()
    session["finished_at"] = None
    session["completion_type"] = None
    session["notes"] = {}


def finish_game_if_solved(board):
    if (
        session.get("finished_at") is None
        and board == session["solution"]
    ):
        session["finished_at"] = time.time()
        session["completion_type"] = "manual"


@app.route("/")
def starpage():
    difficulty = request.args.get("difficulty")

    if "puzzle" not in session or difficulty is not None:
        create_new_game(difficulty)

    if "current_board" not in session:
        session["current_board"] = [
            row.copy() for row in session["puzzle"]
        ]

    if "notes" not in session:
        session["notes"] = {}

    return render_template(
        "index.html",
        sudoku=session["current_board"],
        puzzle=session["puzzle"],
        difficulty=session["difficulty"],
        start_time=session.get("start_time", time.time()),
        finished_at=session.get("finished_at"),
        completion_type=session.get("completion_type"),
        notes=session["notes"]
    )


@app.route("/solve", methods=["POST"])
def solve():
    if "solution" not in session or "puzzle" not in session:
        return "No active game", 400

    if session.get("finished_at") is not None:
        return redirect(url_for("starpage"))

    solved_board = copy.deepcopy(session["solution"])

    session["current_board"] = solved_board
    session["notes"] = {}
    session["finished_at"] = time.time()
    session["completion_type"] = "auto"

    return redirect(url_for("starpage"))


@app.route("/new-game", methods=["POST"])
def new_game():
    difficulty = request.form.get("difficulty", "medium")

    create_new_game(difficulty)

    return redirect(url_for("starpage"))


@app.route("/hint", methods=["POST"])
def hint():
    if session.get("finished_at") is not None:
        return jsonify({"error": "Game already completed"}), 403

    if (
        "solution" not in session
        or "current_board" not in session
        or "puzzle" not in session
    ):
        return jsonify({"error": "No active game"}), 400

    board = session["current_board"]
    solution = session["solution"]
    puzzle = session["puzzle"]

    candidates = []

    for row in range(9):
        for column in range(9):
            if (
                puzzle[row][column] == 0
                and board[row][column] != solution[row][column]
            ):
                candidates.append((row, column))

    if not candidates:
        return jsonify({"message": "No hints available"})

    row, column = random.choice(candidates)
    number = solution[row][column]

    board[row][column] = number
    session["current_board"] = board

    finish_game_if_solved(board)

    return jsonify({
        "row": row,
        "column": column,
        "number": number,
        "finished": session.get("finished_at") is not None,
        "finished_at": session.get("finished_at")
    })


@app.route("/reset", methods=["POST"])
def reset_puzzle():
    if session.get("finished_at") is not None:
        return jsonify({"error": "Game already completed"}), 403
    if "puzzle" not in session:
        return jsonify({"error": "No active game"}), 400

    session["current_board"] = [
        row.copy() for row in session["puzzle"]
    ]
    session["notes"] = {}
    return jsonify({"success": True})


@app.route("/save-cell", methods=["POST"])
def save_cell():
    if session.get("finished_at") is not None:
        return jsonify({"error": "Game already completed"}), 403
    
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid data"}), 400

    row = data.get("row")
    column = data.get("column")
    value = data.get("value")

    if (
        type(row) is not int
        or type(column) is not int
        or not 0 <= row < 9
        or not 0 <= column < 9
        or type(value) is not int
        or not 0 <= value <= 9
    ):
        return jsonify({"error": "Invalid cell"}), 400

    if (
        "puzzle" not in session
        or "current_board" not in session
        or "solution" not in session
    ):
        return jsonify({"error": "No active game"}), 400

    if session["puzzle"][row][column] != 0:
        return jsonify({"error": "Cannot change a fixed cell"}), 400

    board = session["current_board"]
    board[row][column] = value

    session["current_board"] = board

    finish_game_if_solved(board)

    return jsonify({
        "success": True,
        "finished": session.get("finished_at") is not None,
        "completion_type": session.get("completion_type"),
        "finished_at": session.get("finished_at")
    })


@app.route("/check-solution", methods=["GET"])
def check_solution():
    if "solution" not in session or "current_board" not in session:
        return jsonify({"error": "No active solution"}), 400

    board = session["current_board"]
    solution = session["solution"]

    errors = []

    for row in range(9):
        for column in range(9):
            number = board[row][column]

            if number != 0 and number != solution[row][column]:
                errors.append({"row": row, "column": column})

    return jsonify({
        "errors": errors,
        "complete": board == solution
    })


@app.route("/save-note", methods=["POST"])
def save_note():
    if session.get("finished_at") is not None:
        return jsonify({"error": "Game already completed"}), 403
    if "puzzle" not in session or "current_board" not in session:
        return jsonify({"error": "No active game"}), 400

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid data"}), 400

    row = data.get("row")
    column = data.get("column")
    number = data.get("number")

    if (
        type(row) is not int
        or type(column) is not int
        or type(number) is not int
        or not 0 <= row < 9
        or not 0 <= column < 9
        or not 1 <= number <= 9
    ):
        return jsonify({"error": "Invalid note"}), 400

    if session["puzzle"][row][column] != 0:
        return jsonify({"error": "Cannot edit fixed cells"}), 400

    if session["current_board"][row][column] != 0:
        return jsonify({"error": "Cell already contains a number"}), 400

    notes = session.get("notes", {})
    key = f"{row}-{column}"

    candidates = notes.get(key, []).copy()

    if number in candidates:
        candidates.remove(number)
    else:
        candidates.append(number)

    candidates.sort()

    if candidates:
        notes[key] = candidates
    else:
        notes.pop(key, None)

    session["notes"] = notes

    return jsonify({
        "success": True,
        "notes": candidates
    })


if __name__ == "__main__":
    app.run(debug=True)
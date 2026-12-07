let pendingSave = Promise.resolve();
let notesMode = false;


document.getElementById("notes-button").addEventListener("click", () => {
    notesMode = !notesMode;

    document.getElementById("notes-button").textContent =
        notesMode ? "Notes: On" : "Notes: Off";
});


async function waitForSaves() {
    const activeCell = document.activeElement;

    if (activeCell && activeCell.matches(".sudoku input")) {
        activeCell.blur();
    }

    await pendingSave;
}


async function toggleNote(cell, number) {
    if (cell.readOnly || cell.value !== "") return;

    const cells = [...document.querySelectorAll(".sudoku input")];
    const index = cells.indexOf(cell);
    const row = Math.floor(index / 9);
    const column = index % 9;

    pendingSave = pendingSave
        .catch(() => {})
        .then(async () => {
            const response = await fetch("/save-note", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({ row, column, number })
            });

            if (!response.ok) {
                throw new Error("Could not save note");
            }

            const result = await response.json();
            const container = cell.closest(".cell-container");

            container.querySelectorAll(".cell-notes span").forEach(span => {
                const candidate = Number(span.dataset.number);

                span.textContent = result.notes.includes(candidate)
                    ? candidate
                    : "";
            });

            container.classList.toggle(
                "has-notes",
                result.notes.length > 0
            );
        });

    await pendingSave;
}



document.querySelectorAll(".sudoku input").forEach(input => {
    input.addEventListener("keydown", async (event) => {
        if (!notesMode || input.readOnly) return;
        if (!/^[1-9]$/.test(event.key)) return;

        event.preventDefault();

        try {
            await toggleNote(input, Number(event.key));
        } catch (error) {
            console.error(error);
            alert("Could not save note.");
        }
    });
});



document.querySelectorAll(".sudoku input").forEach((input, index) => {
    input.addEventListener("change", () => {
        if (input.readOnly) return;

        if (notesMode) return;

        const row = Math.floor(index / 9);
        const column = index % 9;
        const value = input.value === "" ? 0 : Number(input.value);

        if (!Number.isInteger(value) || value < 0 || value > 9) {
            alert("Please enter a number between 1 and 9.");
            return;
        }

        pendingSave = pendingSave
            .catch(() => {})
            .then(async () => {
                const response = await fetch("/save-cell", {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json"
                    },
                    body: JSON.stringify({ row, column, value })
                });

                
                if (!response.ok) {
                    throw new Error("Saving failed");
                }

                const result = await response.json();

                if (result.finished && finishedAt == null) {
                    finishedAt = Number(result.finished_at);
                    completionType = result.completion_type;

                    updateTimer();

                    if (completionType === "manual") {
                        lockCompletedGame();
                        showConfetti();
                    }
                }

                const container = input.closest(".cell-container");


                if (container) {
                    container.classList.toggle(
                        "has-notes",
                        value === 0 && [...container.querySelectorAll(".cell-notes span")]
                            .some(span => span.textContent.trim() !== "")
                    );
                }

            });

        pendingSave.catch(error => {
            alert("Could not save your move.");
            console.error(error);
        });
    });
});


document.getElementById("check-button").addEventListener("click", async () => {
    try {
        await waitForSaves();

        const response = await fetch("/check-solution");

        if (!response.ok) {
            throw new Error("Could not check solution");
        }

        const result = await response.json();
        const cells = document.querySelectorAll(".sudoku input");

        cells.forEach(cell => cell.classList.remove("error"));

        result.errors.forEach(error => {
            const index = error.row * 9 + error.column;
            cells[index].classList.add("error");
        });

        if (!result.complete) {
            if (result.errors.length === 0) {
                alert("No mistakes found so far!");
            } else {
                alert(`${result.errors.length} incorrect cell(s) found.`);
        }
    }

    } catch (error) {
        alert("Could not check the Sudoku.");
        console.error(error);
    }
});


document.getElementById("hint-button").addEventListener("click", async () => {
    try {
        await waitForSaves();

        const response = await fetch("/hint", {
            method: "POST"
        });

        if (!response.ok) {
            throw new Error("Could not get hint");
        }

        const result = await response.json();

        if (result.message) {
            alert(result.message);
            return;
        }

        const index = result.row * 9 + result.column;
        const cell = document.querySelectorAll(".sudoku input")[index];

        cell.value = result.number;
        cell.classList.remove("error");
        cell.classList.add("hint");
        cell.dispatchEvent(new Event("input"));

        const container = cell.closest(".cell-container");

        if (container) {
            container.classList.remove("has-notes");
        }

        if (result.finished && finishedAt == null) {
            finishedAt = Number(result.finished_at);
            completionType = "manual";

            updateTimer();
            lockCompletedGame();
            showConfetti();
        }

    } catch (error) {
        alert("Could not get a hint.");
        console.error(error);
    }
});


document.getElementById("reset-button").addEventListener("click", async () => {
    const confirmed = confirm("Reset all your entries?");

    if (!confirmed) return;

    try {
        await waitForSaves();
        const response = await fetch("/reset", {
            method: "POST"
        });

        if (!response.ok) {
            throw new Error("Reset failed");
        }

        window.location.reload();

    } catch (error) {
        alert("Could not reset the puzzle.");
        console.error(error);
    }
});


function updateTimer() {
    const endTime = finishedAt != null
        ? Number(finishedAt)
        : Date.now() / 1000;
    
    const elapsed = Math.max(0, Math.floor(endTime - startTime));

    const minutes = Math.floor(elapsed / 60);
    const seconds = elapsed % 60;

    const formattedTime =
        String(minutes).padStart(2, "0") + ":" +
        String(seconds).padStart(2, "0");

    document.getElementById("timer").textContent = formattedTime;
}


updateTimer();
setInterval(updateTimer, 1000);


document.querySelectorAll(".cell-container").forEach(container => {
    const notes = container.querySelector(".cell-notes");
    const input = container.querySelector("input");

    if (!notes || !input) return;

    const hasNotes = [...notes.querySelectorAll("span")]
        .some(span => span.textContent.trim() !== "");

    container.classList.toggle(
        "has-notes",
        hasNotes && input.value === ""
    );
});


const sudokuCells = document.querySelectorAll(".sudoku input");
let selectedCell = null;

function highlightCells(selectedIndex) {
    const selectedCell = sudokuCells[selectedIndex];
    const selectedNumber = selectedCell.value;

    const selectedRow = Math.floor(selectedIndex / 9);
    const selectedColumn = selectedIndex % 9;

    sudokuCells.forEach((cell, index) => {
        const row = Math.floor(index / 9);
        const column = index % 9;

        cell.classList.remove(
            "highlight",
            "selected",
            "same-number"
        );

        if (row === selectedRow || column === selectedColumn) {
            cell.classList.add("highlight");
        }

        if (
            selectedNumber !== "" &&
            cell.value === selectedNumber
        ) {
            cell.classList.add("same-number");
        }

        if (index === selectedIndex) {
            cell.classList.add("selected");
        }
    });
}

sudokuCells.forEach((input, index) => {
    input.addEventListener("focus", () => {
        selectedCell = input;
        highlightCells(index);
    });

    input.addEventListener("input", () => {
        highlightCells(index);
    });
});


async function enterNumber(number) {
    if (!selectedCell || selectedCell.readOnly) return;

    try {
        if (notesMode) {
            await toggleNote(selectedCell, number);
        } else {
            selectedCell.value = number === 0 ? "" : number;
            selectedCell.classList.remove("error", "hint");

            selectedCell.dispatchEvent(new Event("input"));
            selectedCell.dispatchEvent(new Event("change"));
            
            await pendingSave;

            selectedCell.closest(".cell-container")
                .classList.remove("has-notes");
        }
    } catch (error) {
        console.error(error);
        alert("Could not update the cell.");
    }
}


document.querySelectorAll(".number-button").forEach(button => {
    button.addEventListener("click", () => {
        enterNumber(Number(button.dataset.number));
    });
});


document.getElementById("erase-button").addEventListener("click", async () => {
    
    if (!selectedCell || selectedCell.readOnly) return;

    if (notesMode) {
        if (selectedCell.value !== "") return;

        try {
            await pendingSave;

            const cells = [...document.querySelectorAll(".sudoku input")];
            const index = cells.indexOf(selectedCell);
            const row = Math.floor(index / 9);
            const column = index % 9;

            const container = selectedCell.closest(".cell-container");
            const notes = container.querySelector(".cell-notes");

            const numbers = [...notes.querySelectorAll("span")]
                .filter(span => span.textContent.trim() !== "")
                .map(span => Number(span.dataset.number));

            for (const number of numbers) {
                const response = await fetch("/save-note", {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json"
                    },
                    body: JSON.stringify({ row, column, number })
                });

                if (!response.ok) {
                    throw new Error("Could not erase notes");
                }
            }

            notes.querySelectorAll("span").forEach(span => {
                span.textContent = "";
            });

            container.classList.remove("has-notes");

        } catch (error) {
            console.error(error);
            alert("Could not erase notes.");
        }

    } else {
        await enterNumber(0);
    }
});


function lockCompletedGame() {
    document.querySelectorAll(".sudoku input").forEach(cell => {
        cell.readOnly = true;
    });

    const buttonIds = [
        "notes-button",
        "hint-button",
        "reset-button",
        "erase-button"
    ];

    buttonIds.forEach(id => {
        const button = document.getElementById(id);
        if (button) button.disabled = true;
    });

    document.querySelectorAll(".number-button").forEach(button => {
        button.disabled = true;
    });
}


function updateNumberButtons() {
    const counts = Array(10).fill(0);

    document.querySelectorAll(".sudoku input").forEach(cell => {
        const number = Number(cell.value);

        if (number >= 1 && number <= 9) {
            counts[number]++;
        }
    });

    document.querySelectorAll(".number-button").forEach(button => {
        const number = Number(button.textContent.trim());

        if (number >= 1 && number <= 9) {
            button.style.visibility =
                counts[number] >= 9 ? "hidden" : "visible";
        }
    });
}


document.querySelectorAll(".sudoku input").forEach(input => {
    input.addEventListener("input", updateNumberButtons);
});

updateNumberButtons();

if (finishedAt != null) {
    lockCompletedGame();
}


function showConfetti() {
    const colors = [
        "#315dad",
        "#aac9ff",
        "#60a5fa",
        "#93c5fd",
        "#fbbf24",
        "#34d399"
    ];

    const container = document.createElement("div");
    container.className = "confetti-container";
    document.body.appendChild(container);

    for (let i = 0; i < 90; i++) {
        const piece = document.createElement("div");
        piece.className = "confetti";

        piece.style.left = `${Math.random() * 100}%`;
        piece.style.backgroundColor =
            colors[Math.floor(Math.random() * colors.length)];

        piece.style.animationDelay =
            `${Math.random() * 0.5}s`;

        piece.style.animationDuration =
            `${1.5 + Math.random()}s`;

        container.appendChild(piece);
    }

    setTimeout(() => container.remove(), 3000);
}

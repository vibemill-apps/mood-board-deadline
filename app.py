import os
from flask import Flask, render_template, request, redirect, url_for
from datetime import datetime

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev")

# In-memory data store
boards = {}
next_board_id = 1
next_pin_id = 1

def get_all_boards():
    return list(boards.values())

def get_board(board_id):
    return boards.get(board_id)

def create_board(name, description=""):
    global next_board_id
    board = {
        "id": next_board_id,
        "name": name,
        "description": description,
        "created_at": datetime.now().isoformat(),
        "pins": []
    }
    boards[next_board_id] = board
    next_board_id += 1
    return board

def add_pin(board_id, title, url, deadline_str, tag="", note=""):
    global next_pin_id
    board = boards.get(board_id)
    if not board:
        return None
    pin = {
        "id": next_pin_id,
        "title": title,
        "url": url,
        "deadline": deadline_str,
        "tag": tag,
        "note": note,
        "created_at": datetime.now().isoformat(),
        "completed": False
    }
    board["pins"].append(pin)
    next_pin_id += 1
    return pin

def delete_pin(board_id, pin_id):
    board = boards.get(board_id)
    if not board:
        return False
    for i, pin in enumerate(board["pins"]):
        if pin["id"] == pin_id:
            board["pins"].pop(i)
            return True
    return False

def toggle_pin(board_id, pin_id):
    board = boards.get(board_id)
    if not board:
        return False
    for pin in board["pins"]:
        if pin["id"] == pin_id:
            pin["completed"] = not pin["completed"]
            return True
    return False

def delete_board(board_id):
    return boards.pop(board_id, None)

# Seed some default data
sample_board = create_board("Campaign Moodboard - Spring 2025", "Inspiring visuals for the upcoming product launch")
add_pin(sample_board["id"], "Sunset color palette", "https://example.com/sunset-palette.jpg", "2025-04-15", "colors", "Use warm gradients")
add_pin(sample_board["id"], "Typography example", "https://example.com/type-sample.png", "2025-04-20", "type", "Sans-serif modern")
add_pin(sample_board["id"], "User flow wireframe", "https://example.com/flow.jpg", "2025-04-25", "ux", "Must review by team")
add_pin(sample_board["id"], "Hero image candidate", "https://example.com/hero1.jpg", "2025-04-18", "visuals", "First draft")

sample_board2 = create_board("Music Video Concept", "Visual references for the next single")
add_pin(sample_board2["id"], "Neon lighting reference", "https://example.com/neon.jpg", "2025-05-01", "lighting", "Check color temps")
add_pin(sample_board2["id"], "Costume sketch", "https://example.com/costume.jpg", "2025-05-10", "costume", "Need fabric samples")

@app.route("/")
def home():
    all_boards = get_all_boards()
    return render_template("index.html", boards=all_boards)

@app.route("/board/<int:board_id>")
def view_board(board_id):
    board = get_board(board_id)
    if not board:
        return "Board not found", 404
    return render_template("board.html", board=board)

@app.route("/board/<int:board_id>/pin", methods=["POST"])
def add_pin_route(board_id):
    title = request.form.get("title", "")
    url = request.form.get("url", "")
    deadline = request.form.get("deadline", "")
    tag = request.form.get("tag", "")
    note = request.form.get("note", "")
    if title and url:
        add_pin(board_id, title, url, deadline, tag, note)
    return redirect(url_for("view_board", board_id=board_id))

@app.route("/board/<int:board_id>/pin/<int:pin_id>/delete", methods=["POST"])
def delete_pin_route(board_id, pin_id):
    delete_pin(board_id, pin_id)
    return redirect(url_for("view_board", board_id=board_id))

@app.route("/board/<int:board_id>/pin/<int:pin_id>/toggle", methods=["POST"])
def toggle_pin_route(board_id, pin_id):
    toggle_pin(board_id, pin_id)
    return redirect(url_for("view_board", board_id=board_id))

@app.route("/board/new", methods=["GET", "POST"])
def new_board():
    if request.method == "POST":
        name = request.form.get("name", "")
        description = request.form.get("description", "")
        if name:
            create_board(name, description)
        return redirect(url_for("home"))
    return render_template("new_board.html")

@app.route("/board/<int:board_id>/delete", methods=["POST"])
def delete_board_route(board_id):
    delete_board(board_id)
    return redirect(url_for("home"))

if __name__ == "__main__":
    app.run(debug=True)

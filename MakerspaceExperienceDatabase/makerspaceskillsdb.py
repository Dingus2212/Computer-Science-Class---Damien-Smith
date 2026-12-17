import os
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from tinydb import TinyDB, Query

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

userDB = TinyDB("users.json")
User = Query()

Makerspace_Tools = ["SLA Printer", "FDM Printer", "Laser Cutter"]

if len(userDB) == 0:
    userDB.insert_multiple([
        {
            "id": "u_001",
            "username": "Damien",
            "tool_experience": {
                "SLA Printer": "Intermediate",
                "FDM Printer": "Intermediate",
                "Laser Cutter": "Intermediate"
            },
            "school_email": "dsmith@fulton-school.org",
            "grade": "12"
        },
        {
            "id": "u_002",
            "username": "Peter",
            "tool_experience": {
                "SLA Printer": "Intermediate",
                "FDM Printer": "Intermediate",
                "Laser Cutter": "Intermediate"
            },
            "school_email": "dsmith@fulton-school.org",
            "grade": "12"
        }
    ])

# update functions

def update_student_experience(user_id, tool_name, new_level):
    student = userDB.get(User.id == user_id)
    if not student:
        return "Student not found"

    student.setdefault("tool_experience", {})[tool_name] = new_level
    userDB.update(student, doc_ids=[student.doc_id])
    return f"Updated {student['username']} ({tool_name} -> {new_level})"


def add_student(user_id, username, email="", grade=""):
    if userDB.contains(User.id == user_id):
        return "ID already exists"

    new_user = {
        "id": user_id,
        "username": username,
        "school_email": email,
        "grade": grade,
        "tool_experience": {tool: "Beginner" for tool in Makerspace_Tools}
    }
    userDB.insert(new_user)
    return f"Added {username}"


def delete_student(user_id):
    removed = userDB.remove(User.id == user_id)
    if not removed:
        return "Student not found"
    return f"Removed {user_id}"


class RequestHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/":
            html_path = os.path.join(BASE_DIR, "MakerspaceDB.html")
            with open(html_path, "rb") as f:
                webpage = f.read()
            self.send_response(200)
            self.send_header("Content-type", "text/html")
            self.end_headers()
            self.wfile.write(webpage)

    def do_POST(self):
        content_length = int(self.headers["Content-Length"])
        raw_text = self.rfile.read(content_length).decode("utf8")
        data = json.loads(raw_text)

        action = data.get("action", "")
        value = data.get("value", {})
        print(f"action: {action} & value: {value}")

        rData = {}

        if action == "getUsers":
            rData["item"] = "userTable"
            rData["users"] = userDB.all()
            rData["tools"] = Makerspace_Tools

        elif action == "updateExperience":
            msg = update_student_experience(value["user_id"], value["tool"], value["level"])
            rData["item"] = "refreshTable"
            rData["status"] = msg
            rData["users"] = userDB.all()
            rData["tools"] = Makerspace_Tools

        elif action == "addStudent":
            msg = add_student(
                value["id"],
                value["username"],
                value.get("email", ""),
                value.get("grade", "")
            )
            rData["item"] = "refreshTable"
            rData["status"] = msg
            rData["users"] = userDB.all()
            rData["tools"] = Makerspace_Tools

        elif action == "deleteStudent":
            msg = delete_student(value["user_id"])
            rData["item"] = "refreshTable"
            rData["status"] = msg
            rData["users"] = userDB.all()
            rData["tools"] = Makerspace_Tools

        self.send_response(200)
        self.send_header("Content-type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(rData).encode("utf8"))

#server only starts when you run file directly
if __name__ == "__main__":
    port = 8000
    server = HTTPServer(("localhost", port), RequestHandler)
    print(f"Listening on http://localhost:{port}")
    server.serve_forever()

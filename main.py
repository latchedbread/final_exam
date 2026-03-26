import threading
from server import RobotServer
from client import RobotGui
import tkinter as tk


def start_server():
    server = RobotServer("localhost", 9999, "robot.db")
    server.start()


if __name__ == "__main__":
    # start server in background thread
    server_thread = threading.Thread(target=start_server)
    server_thread.daemon = True
    server_thread.start()

    # launch GUI on main thread
    root = tk.Tk()
    app = RobotGui(root)
    root.mainloop()
REMOTE CONTROL ROBOT SIM


FILES IN PROJECT:
-server.py -  This has the RobotServer class. This class handles things like threading, persistent TCP socket connections, and 3-byte input validation, and finally db querying.
-client.py - This is the file that contains both the RobotClient AND the RobotGui classes. These two collectively handle connection state, possible socket timeouts, the GUI, and UI updates.
-database.py - This is where the database class lives. It hanldes the creation of the table, and parameterized query searching.
-main.py - This orchestrates the entire application by starting the server on a daemon thread and beginning the Tkinter main loop.
-testcases.py - This is a testing file that checks not just the local db logic but also the live TCP server validation handling.

HOW TO RUN:
1- Open your terminal and type: "python3 main.py"
2- While in the gui click "connect" (the default will be "localhost:9999")
3- Select a movement/command for the robot and click "send". After clicking this the status will update at the bottom of the GUI window.
4- For testing the robustness of the system by itself, open a SECOND terminal window while main.py is STILL running and input the following command into your terminal "python3 testcases.py"


SYSTEM ARCHITECTURE + DESIGN DECISIONS
-Modularity design: The project isolates tasks/concerns to each of its respective classes. The RobotGui class doesnt know anything about sockets; it trusts RobotClient for socket related tasks.
    This same concept is there with RobotServer. It doesnt know anything about SQL syntax, but trusts the DataBase class do to SQL related tasks.

-Scalability Strategy: The client and server make a persistent TCP connection using a while true loop within the servers handle_client method. Unlike other designs that recreates sockets for every message, this design strategy
 ensure scaling will go well.

-Robustness/Error handling design: The server socket uses "settimeout(1.0) during the accept() loop, which stops blocking and allows clean shutdowns of threads.
    Additionally, The client will deal with socket.timeout and drops in connection. This automatically gives warning to the user, and makes the gui go to a disconnected state in the case of the server crashing.
    Finally to increase robustness of this application, db queries use parameterized statements (?) to stop any potention SQL injections from happening.

-Notes on AI implementation of my design
    -There were parts of the design phase since I am still a student learning about Python, to ensure I was fooliwng the best modern practices of Python.
    -Just to make it clear, the  following sections of code where I utilized AI suggestions I fully understand on my own:
        1- Typing: I was suggested to use -> str | None type hint in database.py. I chose this instead of importing Optional from the typing module to make sure I wasnt using more imports than I needed.
        2- Connections + Context Mangers: An implementation suggestion that I received was to use a connection-per-request model. While looking into this further with my Architectural design, I refactored this suggestion into
        a robust while true loop in the handle_client method. I specefically used ai's suggestion of using a with conn: context manager along using a try/except block. The purpose of this is to make sure that if the client forcefully ceases connection, the socket
        gets released without crashing the main server thread.
        3- Idempotency: The last ai suggestion that I ended implementing in my final design was executemany in combination with INSERT OR IGNORE in the table_setup() method. This was implemented because it stops primary keys from colliding if the program is run multiple times.
        which makes the data base strong.

        If you read this far thank you for a good quarter!
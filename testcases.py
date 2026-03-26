import socket
import time
from database import DataBase

def run_tests():
    """
    validation of the SQLite database logic, on its own
    """
    print("Running Db logic tests")
    db = DataBase("robot.db")
    db.table_setup()

    tests = [
        ("000", "Stop"),
        ("001", "Power On"),
        ("010", "Move Forward"),
        ("101", "Turn Right"),
        ("110", "Raise Arm"),
        ("999", None),  # invalid opcode
    ]

    for opcode, expected in tests:
        result = db.get_action_for_opcode(opcode)
        status = "PASS" if result == expected else "FAIL"
        print(f"[{status}] opcode='{opcode}' expected='{expected}' got='{result}'")

def running_server_tests():
    """
    this is validation of the servers robustness by connecting as a headless client.
    It makes sure that validation and socket handling meet the requirements.
    main.py will be running before this gets executed.
    """
    tests = [
        ("010", "Robot moving forward"), 
        ("111", "Robot lowering arm"),   
        ("999", "Invalid command"),      
        ("10", "Invalid command"),       
        ("0100", "Invalid command")      
    ]

    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.connect(("localhost", 9999))
            for opcode, expected in tests:
                s.sendall(opcode.encode('utf-8'))
                response = s.recv(1024).decode('utf-8')
                status = "PASS" if response == expected else "FAIL"
                print(f"[{status}] Send='{opcode:<4}'      Expected={expected:<20}    Got'{response}'")
    
    except ConnectionRefusedError:
        print("Fail. Could not be connected to the server. Please make sure that main.py is running in another terminal.")

if __name__ == "__main__":
    run_tests()
    #pause quickly before trying the network test.
    time.sleep(1)
    running_server_tests()
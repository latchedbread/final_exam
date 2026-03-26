from database import DataBase

def run_tests():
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

if __name__ == "__main__":
    run_tests()

import sqlite3
import logging

class DataBase:

    def __init__(self, db_path ):
        
        self._db_path = db_path
    

    def table_setup(self):
        """
        Initialization of the commands table, populates with default opcodes.
        Uses either INSERT or IGNORE to make sure it can be run multiple times safely.
        """
        with sqlite3.connect(self._db_path) as conn:
            cursor = conn.cursor()

            #command table creation

            cursor.execute("""
            CREATE TABLE IF NOT EXISTS commands (
                opcode TEXT PRIMARY KEY,
                action TEXT NOT NULL
            )
        """)
            
            #opcode insertion
            opcodes = [
                ("000", "Stop"),
            ("001", "Power On"),
            ("010", "Move Forward"),
            ("011", "Move Backward"),
            ("100", "Turn Left"),
            ("101", "Turn Right"),
            ("110", "Raise Arm"),
            ("111", "Lower Arm"),
            ]
            #  executemany used here over a loop of execute() calls to strengthen scalablility and efficency.
            #all of the insertions will be executed in one single batch
            cursor.executemany(
                "INSERT OR IGNORE INTO commands (opcode, action) VALUES (?, ?)",
                opcodes
            )

            conn.commit()
    
    
    def get_action_for_opcode(self, opcode: str) -> str | None:
        """
        Retrieval of the corresponding robot action given a 3-bit opcode.

        type hint -> str | None: to indicate that the function will return either a string or nothing at all
        typing module import no longer needed.
        """
        try:
          with sqlite3.connect(self._db_path) as conn:
              cursor = conn.cursor()
              #use of parameterized query ? stops SQL injections from happening.
              cursor.execute("SELECT action FROM commands WHERE opcode = ?", (opcode,))
              result = cursor.fetchone()
              if result is None:
                  return None
              else:
                  return result[0]
        except sqlite3.Error as e:
            logging.error(f"Database error: {e}")
            return None




              


           

        
        

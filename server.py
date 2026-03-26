import socket
import threading
from database import DataBase
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)


class RobotServer:

    def __init__(self,host,port, db_path):
        
        self._host = host
        self._port = port
        self._db = DataBase(db_path)
        self._db.table_setup()
        self._running = False
    

    def start(self):
        self._running = True
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as soc:
             soc.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)  
             soc.bind((self._host, self._port))
             soc.listen()
             logging.info(f"Server listening on {self._host}:{self._port}")
             while self._running:
                  conn , addr = soc.accept()
                  
                  thread = threading.Thread(target=self.handle_client, args=(conn, addr))
                  thread.daemon = True
                  thread.start()

            


    def stop(self):
        self._running = False
        logging.info("Server is shutting down.")
    
    def handle_client(self, conn, address):
        #implemented an ai suggestion of wrapping logic within a try/excpet with a finally block
        #Doing this, will make sure that conn.close() always runs even if recv() or sendall() raises an exception because of a dropped connection or bad data.
        try:
        
            logging.info(f"Client connected: {address}")
        

            data = conn.recv(1024)
            converted = data.decode('utf-8').strip()
            
            if len(converted) == 3:
                    action = self._db.get_action_for_opcode(converted)
                    if action:
                        response = f"Robot {action.lower()}"
                        logging.info(f"Opcode received: {converted} → Action: {action}")
                    else:
                        response = "Invalid command"
                        logging.warning(f"Unknown opcode: {converted}")
            else:
                response = "Invalid command"
                logging.warning(f"Invalid opcode length: '{converted}'")
            
            conn.sendall(response.encode('utf-8'))
        
        except Exception as e:
            logging.error(f"Error handling client {address}: {e}")
        finally:
        
            conn.close()




    def __str__(self):
        return f"RobotServer on {self._host}: {self._port}"



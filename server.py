import socket
import threading
from database import DataBase
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)


class RobotServer:
    """
    This is the tcp server that will listen for 3-bit opcodes from the RobotClient
    It Queries the SQlite db and finally will return status messages
    It was created to be able to handle persistent connections and clean shutdowns.
    """

    def __init__(self,host,port, db_path):
        
        self._host = host
        self._port = port
        self._db = DataBase(db_path)
        self._db.table_setup()
        self._running = False
        #gives us access to it and allows us to close it in stop()
        self._server_socket = None
    

    def start(self):
        self._running = True
        self._server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self._server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)  
        self._server_socket.bind((self._host, self._port))
        self._server_socket.listen()
        # timeout here allows for the accept() call to unblock every second.
        self._server_socket.settimeout(1.0)
        
        logging.info(f"Server listening on {self._host}:{self._port}")
        
        while self._running:
            try:
                  conn , addr = self._server_socket.accept()
                  thread = threading.Thread(target=self.handle_client, args=(conn, addr))
                  thread.daemon = True
                  thread.start()
            except socket.timeout:
                #this is normal behavior
                #it will unblock, loop back up and finally check if self._running is still True
                continue
            except Exception as e:
                if self._running:
                    logging.error(f"Accept error: {e}")

            


    def stop(self):
        self._running = False
        if self._server_socket:
            #a safe release of the port
            self._server_socket.close()
        logging.info("Server is shutting down.")
    
    def handle_client(self, conn, address):
        """
        Keeps a while loop going to be able to handle continous commands from a singular client
        Implemented an ai suggestion using the with conn context manager with a try/except block.
        The block ensures that if the cleint forcefully disconnects, the socket will get safely released without actually crashing the main server thread.
        """
    
        logging.info(f"Client connected: {address}")

        with conn:
         try:
            #the loop will keep listening for commands from the same client
           while True: 
        

             data = conn.recv(1024)

             if not data:
                 break
             
             converted = data.decode('utf-8').strip()
              #validation
             if len(converted) == 3:
                     action = self._db.get_action_for_opcode(converted)
                     if action:
                         #mapping of the db action to match the "ing" grammar.
                         grammar_map = {
                                "stop": "stopping",
                                "power on": "powering on",
                                "move forward": "moving forward",
                                "move backward": "moving backward",
                                "turn left": "turning left",
                                "turn right": "turning right",
                                "raise arm": "raising arm",
                                "lower arm": "lowering arm"
                            }
                         action_formatted = grammar_map.get(action.lower(),action.lower())

                         response = f"Robot {action_formatted}"
                         logging.info(f"Opcode received: {converted} → Action: {action}")
                     else:
                         response = "Invalid command"
                         logging.warning(f"Unknown opcode: {converted}")
             else:
                 response = "Invalid command"
                 logging.warning(f"Invalid opcode length: '{converted}'")
            
             conn.sendall(response.encode('utf-8'))
          # handling for if the client crashes or a force quit actually occurs.
         except ConnectionResetError:
                logging.warning(f"Client {address} connection dropped unexpectedly.")
         except Exception as e:
                logging.error(f"Error handling client {address}: {e}")
                
        logging.info(f"Client disconnected: {address}")




    def __str__(self):
        return f"RobotServer on {self._host}: {self._port}"



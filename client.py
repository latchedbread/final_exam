import socket
import tkinter as tk
from tkinter import messagebox
import logging

class RobotClient:
    """
    Has the TCP networking logic
    It has a persistent socket connection to the server for low latency and efficient command transmissions.
    """

    def __init__(self, host, port):
        self._host = host
        self._port = port
        #no connection has been formed yet
        self._socket = None
    

    def connect(self):
           #timeout so the gui doesnt hangout if the server happens to be down
           self._socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
           self._socket.settimeout(3.0)
           self._socket.connect((self._host, self._port))
           #the timeout will get removed after a sucessfull connection
           self._socket.settimeout(None)
          
    

    def send_command(self, opcode:str) -> str:
        """
        Transmission of opcode over the persistent socket
        
        AI design implementation into my architecture: Reused the old socket for all commands, instead of opening and closing a new socket for each button clicked.
        This greatly improves the efficiency of the networ and prevents the port from getting overworked.
        """
        
        if not self._socket:
             raise ConnectionError("No active socket connection.")
        
        self._socket.sendall(opcode.encode('utf-8'))
        data = self._socket.recv(1024)

        #handling for the case where the server unexpectedly drops
        if not data:
             raise ConnectionAbortedError("Server closed the connection.")
        
        return data.decode('utf-8').strip()

    
    
    def disconnect(self):
         if self._socket is not None:
              self._socket.close()
              self._socket = None
    
    def __repr__(self):
         return f"RobotClient(host={self._host}, port={self._port})"


class RobotGui:
     """
     This is the gui for the entire program
     It seperates the display logic away from the networking logic to ensure modularity.
     """
     
     def __init__(self, root):
          self._root = root
          self._root.title("Robot Controller")
          self._client = None
          self._selected_command = tk.StringVar(value="000")

          #this is font + button sizing
          self._font = ("Segoe UI", 12)
          self._btn_config = {"font": self._font, "width": 12}

          self._build_connection_frame()
          self._build_command_frame()
          self._build_status_frame()
    

     def _build_connection_frame(self):
            #ai generated boilerplate code to create tk labels (LabelFrame, Label, Entry, Button)
            # Grid() will position the widgets in rows/columns, and sticky="ew" stretches
            # the widget in a horizontal fashion, and that the columnspan merges the columns to be used by the connect button.
            
            frame = tk.LabelFrame(self._root, text="Connection", padx=10, pady=10)
            frame.grid(row=0, column=0, padx=10, pady=10, sticky="ew")

            # IP row
            tk.Label(frame, text="Server IP:", font=self._font).grid(row=0, column=0, sticky="w")
            self._ip_entry = tk.Entry(frame,font=self._font)
            self._ip_entry.insert(0, "localhost")  # default value
            self._ip_entry.grid(row=0, column=1, padx=5)

            # Port row
            tk.Label(frame, text="Port:", font=self._font).grid(row=1, column=0, sticky="w")
            self._port_entry = tk.Entry(frame,font=self._font)
            self._port_entry.insert(0, "9999")  # default value
            self._port_entry.grid(row=1, column=1, padx=5)

            # Connect button
            self._connect_btn = tk.Button(frame, text="Connect",font=self._font, width=12, command=self._on_connect)
            self._connect_btn.grid(row=2, column=0, columnspan=2, pady=5)
     
     def _build_command_frame(self):
          frame = tk.LabelFrame(self._root, text="Commands", padx=10,pady=10)
          frame.grid(row=1, column=0, padx=10, pady=10, sticky="ew")

          movement_frame = tk.LabelFrame(frame, text="Movement", padx=10, pady=10)
          movement_frame.grid(row=0, column=0, padx=5, pady=5)

          
          tk.Radiobutton(movement_frame, text="Stop", font=self._font, variable=self._selected_command, value="000").grid(row=0, column=0, sticky="w")
          tk.Radiobutton(movement_frame, text="Power On", font=self._font, variable=self._selected_command, value="001").grid(row=1, column=0, sticky="w")
          tk.Radiobutton(movement_frame, text="Forward", font=self._font, variable=self._selected_command,value="010").grid(row=2, column=0, sticky="w")
          tk.Radiobutton(movement_frame, text="Backward", font=self._font, variable=self._selected_command, value="011").grid(row=3, column=0, sticky="w")

          tk.Button(movement_frame, text="Send", font=self._font, width=12, command=self._on_send).grid(row=4, column=0, pady=5)

          #direction buttons
          direction_frame = tk.LabelFrame(frame, text="Direction", padx=10, pady=10)
          direction_frame.grid(row=0, column=1, padx=5, pady=5)
          
          
          tk.Button(direction_frame, text="Turn Left", font=self._font, width=12,command=lambda: self._on_send("100")).grid(row=0, column=0, pady=3)
          tk.Button(direction_frame, text="Turn Right", font=self._font, width=12, command=lambda: self._on_send("101")).grid(row=1, column=0, pady=3)

          #arm buttons
          arm_frame = tk.LabelFrame(frame, text="Arm", padx=10, pady=10)
          arm_frame.grid(row=0, column=2, padx=5, pady=5)

          tk.Button(arm_frame, text="Raise Arm",  font=self._font, width=12, command=lambda: self._on_send("110")).grid(row=0, column=0, pady=3)
          tk.Button(arm_frame, text="Lower Arm", font=self._font, width=12, command=lambda: self._on_send("111")).grid(row=1, column=0, pady=3)
     
     def _build_status_frame(self):
          frame_label = tk.LabelFrame(self._root, text="Status", padx=10,pady=10)
          frame_label.grid(row=2, column=0, padx=10, pady=10, sticky="ew" )

          #this is the last command row
          tk.Label(frame_label, text="Last Command:",font=self._font).grid(row=0, column=0, sticky="w")
          self._last_command_var = tk.StringVar(value="None")
          tk.Label(frame_label, textvariable=self._last_command_var, font=self._font).grid(row=0, column=1, sticky="w")

          #the server response row
          tk.Label(frame_label, text="Server Response:", font=self._font).grid(row=1, column=0, sticky="w")
          self._response_var = tk.StringVar(value="None")
          tk.Label(frame_label, textvariable=self._response_var, font=self._font).grid(row=1, column=1, sticky="w")


     
     def _on_connect(self):
        if self._client is not None:
            self._client.disconnect()
            self._client = None
            self._connect_btn.config(text="Connect")
            logging.info("Disconnected from server.")
            return
        host = self._ip_entry.get()
        port = int(self._port_entry.get())

        try:

            #client creation + connection
            self._client = RobotClient(host, port)
            self._client.connect()
            self._connect_btn.config(text="Disconnect")
            logging.info(f"Connected to {host}:{port}")
        except Exception as e:
             messagebox.showerror("Connection Failed", f"Could not connect to {host}:{port}\n{e}")
             self._client = None


     def _on_send(self, opcode=None):
        if self._client is None:
             messagebox.showwarning("Not Connected", "Please connect to the server first.")
             return
        if opcode is None:
             opcode = self._selected_command.get()
        
        try:
        
            response = self._client.send_command(opcode)
            self._last_command_var.set(opcode)
            self._response_var.set(response)
        except Exception as e:
             messagebox.showerror("Sorry, Send Failed", f"Failed to send command: {e}") 
    
     def __str__(self):
        return f"RobotGui(title={self._root.title()})"

     def __repr__(self):
        return f"RobotGui(root={self._root}, client={self._client})"

    

    





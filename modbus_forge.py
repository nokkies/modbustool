import tkinter as tk
from tkinter import ttk, messagebox
import threading
from pymodbus.client import ModbusTcpClient
from pymodbus.exceptions import ConnectionException

class ModbusService:
    def __init__(self):
        self.client = None
        self.is_connected = False

    def connect(self, host, port):
        self.client = ModbusTcpClient(host, port=port)
        try:
            self.is_connected = self.client.connect()
            return self.is_connected
        except Exception as e:
            print(f"Error connecting to Modbus server: {e}")
            self.is_connected = False
            return False

    def disconnect(self):
        if self.client:
            self.client.close()
        self.is_connected = False

    def read_coils(self, address, count):
        if not self.is_connected:
            return None, "Not connected"
        try:
            rr = self.client.read_coils(address, count, unit=1)
            if rr.isError():
                return None, str(rr)
            return rr.bits[:count], None
        except Exception as e:
            return None, str(e)

    def read_holding_registers(self, address, count):
        if not self.is_connected:
            return None, "Not connected"
        try:
            rr = self.client.read_holding_registers(address, count, unit=1)
            if rr.isError():
                return None, str(rr)
            return rr.registers, None
        except Exception as e:
            return None, str(e)

    def write_coil(self, address, value):
        if not self.is_connected:
            return False, "Not connected"
        try:
            rq = self.client.write_coil(address, value, unit=1)
            if rq.isError():
                return False, str(rq)
            return True, None
        except Exception as e:
            return False, str(e)

    def write_register(self, address, value):
        if not self.is_connected:
            return False, "Not connected"
        try:
            rq = self.client.write_register(address, value, unit=1)
            if rq.isError():
                return False, str(rq)
            return True, None
        except Exception as e:
            return False, str(e)

class ModbusForgeApp:
    def __init__(self, root):
        self.root = root
        self.root.title("ModbusForge")
        self.root.geometry("600x600")
        self.modbus_service = ModbusService()

        # Main frame
        main_frame = tk.Frame(self.root)
        main_frame.pack(padx=10, pady=10, fill='both', expand=True)

        # Connection Frame
        self._create_connection_frame(main_frame)

        # Data Frame
        self._create_data_frame(main_frame)

    def _create_connection_frame(self, parent):
        connection_frame = ttk.LabelFrame(parent, text="Connection")
        connection_frame.pack(fill="x", expand="no", padx=10, pady=5)

        ip_label = ttk.Label(connection_frame, text="IP Address:")
        ip_label.grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.ip_entry = ttk.Entry(connection_frame)
        self.ip_entry.grid(row=0, column=1, padx=5, pady=5, sticky="ew")
        self.ip_entry.insert(0, "127.0.0.1")

        port_label = ttk.Label(connection_frame, text="Port:")
        port_label.grid(row=1, column=0, padx=5, pady=5, sticky="w")
        self.port_entry = ttk.Entry(connection_frame)
        self.port_entry.grid(row=1, column=1, padx=5, pady=5, sticky="ew")
        self.port_entry.insert(0, "502")

        self.connect_button = ttk.Button(connection_frame, text="Connect", command=self.toggle_connection)
        self.connect_button.grid(row=2, column=0, columnspan=2, pady=10)

        self.status_label = ttk.Label(connection_frame, text="Status: Disconnected", foreground="red")
        self.status_label.grid(row=3, column=0, columnspan=2, pady=5)

        connection_frame.columnconfigure(1, weight=1)

    def _create_data_frame(self, parent):
        data_frame = ttk.LabelFrame(parent, text="Data Operations")
        data_frame.pack(fill="both", expand="yes", padx=10, pady=5)

        # Read Coils
        read_coils_frame = ttk.Frame(data_frame)
        read_coils_frame.pack(fill="x", padx=5, pady=5)
        ttk.Label(read_coils_frame, text="Read Coils:").pack(side="left")
        ttk.Label(read_coils_frame, text="Addr:").pack(side="left")
        self.read_coil_addr_entry = ttk.Entry(read_coils_frame, width=5)
        self.read_coil_addr_entry.pack(side="left")
        self.read_coil_addr_entry.insert(0, "0")
        ttk.Label(read_coils_frame, text="Count:").pack(side="left")
        self.read_coil_count_entry = ttk.Entry(read_coils_frame, width=5)
        self.read_coil_count_entry.pack(side="left")
        self.read_coil_count_entry.insert(0, "10")
        ttk.Button(read_coils_frame, text="Read", command=self.read_coils).pack(side="left", padx=5)
        self.coils_result_label = ttk.Label(read_coils_frame, text="Result: []")
        self.coils_result_label.pack(side="left")

        # Read Holding Registers
        read_regs_frame = ttk.Frame(data_frame)
        read_regs_frame.pack(fill="x", padx=5, pady=5)
        ttk.Label(read_regs_frame, text="Read Registers:").pack(side="left")
        ttk.Label(read_regs_frame, text="Addr:").pack(side="left")
        self.read_reg_addr_entry = ttk.Entry(read_regs_frame, width=5)
        self.read_reg_addr_entry.pack(side="left")
        self.read_reg_addr_entry.insert(0, "0")
        ttk.Label(read_regs_frame, text="Count:").pack(side="left")
        self.read_reg_count_entry = ttk.Entry(read_regs_frame, width=5)
        self.read_reg_count_entry.pack(side="left")
        self.read_reg_count_entry.insert(0, "10")
        ttk.Button(read_regs_frame, text="Read", command=self.read_registers).pack(side="left", padx=5)
        self.regs_result_label = ttk.Label(read_regs_frame, text="Result: []")
        self.regs_result_label.pack(side="left")

        # Write Coil
        write_coil_frame = ttk.Frame(data_frame)
        write_coil_frame.pack(fill="x", padx=5, pady=5)
        ttk.Label(write_coil_frame, text="Write Coil:").pack(side="left")
        ttk.Label(write_coil_frame, text="Addr:").pack(side="left")
        self.write_coil_addr_entry = ttk.Entry(write_coil_frame, width=5)
        self.write_coil_addr_entry.pack(side="left")
        self.write_coil_addr_entry.insert(0, "0")
        ttk.Label(write_coil_frame, text="Value (0 or 1):").pack(side="left")
        self.write_coil_value_entry = ttk.Entry(write_coil_frame, width=5)
        self.write_coil_value_entry.pack(side="left")
        self.write_coil_value_entry.insert(0, "1")
        ttk.Button(write_coil_frame, text="Write", command=self.write_coil).pack(side="left", padx=5)
        self.write_coil_status_label = ttk.Label(write_coil_frame, text="")
        self.write_coil_status_label.pack(side="left")

        # Write Register
        write_reg_frame = ttk.Frame(data_frame)
        write_reg_frame.pack(fill="x", padx=5, pady=5)
        ttk.Label(write_reg_frame, text="Write Register:").pack(side="left")
        ttk.Label(write_reg_frame, text="Addr:").pack(side="left")
        self.write_reg_addr_entry = ttk.Entry(write_reg_frame, width=5)
        self.write_reg_addr_entry.pack(side="left")
        self.write_reg_addr_entry.insert(0, "0")
        ttk.Label(write_reg_frame, text="Value:").pack(side="left")
        self.write_reg_value_entry = ttk.Entry(write_reg_frame, width=5)
        self.write_reg_value_entry.pack(side="left")
        self.write_reg_value_entry.insert(0, "0")
        ttk.Button(write_reg_frame, text="Write", command=self.write_register).pack(side="left", padx=5)
        self.write_reg_status_label = ttk.Label(write_reg_frame, text="")
        self.write_reg_status_label.pack(side="left")

    def _execute_in_thread(self, target, *args):
        thread = threading.Thread(target=target, args=args)
        thread.daemon = True
        thread.start()

    def toggle_connection(self):
        if self.modbus_service.is_connected:
            self.modbus_service.disconnect()
            self.status_label.config(text="Status: Disconnected", foreground="red")
            self.connect_button.config(text="Connect")
        else:
            ip = self.ip_entry.get()
            port = int(self.port_entry.get())
            self.status_label.config(text="Status: Connecting...", foreground="orange")
            self._execute_in_thread(self._connect_thread, ip, port)

    def _connect_thread(self, ip, port):
        success = self.modbus_service.connect(ip, port)
        self.root.after(0, self._update_status, success)

    def _update_status(self, is_connected):
        if is_connected:
            self.status_label.config(text="Status: Connected", foreground="green")
            self.connect_button.config(text="Disconnect")
        else:
            self.status_label.config(text="Status: Connection Failed", foreground="red")
            self.connect_button.config(text="Connect")
            messagebox.showerror("Connection Error", "Failed to connect to the Modbus server.")

    def read_coils(self):
        if not self.modbus_service.is_connected:
            messagebox.showwarning("Warning", "Not connected to any server.")
            return
        addr = int(self.read_coil_addr_entry.get())
        count = int(self.read_coil_count_entry.get())
        self._execute_in_thread(self._read_coils_thread, addr, count)

    def _read_coils_thread(self, addr, count):
        result, error = self.modbus_service.read_coils(addr, count)
        self.root.after(0, self._update_coils_result, result, error)

    def _update_coils_result(self, result, error):
        if error:
            self.coils_result_label.config(text=f"Error: {error}")
        else:
            self.coils_result_label.config(text=f"Result: {result}")

    def read_registers(self):
        if not self.modbus_service.is_connected:
            messagebox.showwarning("Warning", "Not connected to any server.")
            return
        addr = int(self.read_reg_addr_entry.get())
        count = int(self.read_reg_count_entry.get())
        self._execute_in_thread(self._read_registers_thread, addr, count)

    def _read_registers_thread(self, addr, count):
        result, error = self.modbus_service.read_holding_registers(addr, count)
        self.root.after(0, self._update_registers_result, result, error)

    def _update_registers_result(self, result, error):
        if error:
            self.regs_result_label.config(text=f"Error: {error}")
        else:
            self.regs_result_label.config(text=f"Result: {result}")

    def write_coil(self):
        if not self.modbus_service.is_connected:
            messagebox.showwarning("Warning", "Not connected to any server.")
            return
        addr = int(self.write_coil_addr_entry.get())
        value = int(self.write_coil_value_entry.get())
        self._execute_in_thread(self._write_coil_thread, addr, value)

    def _write_coil_thread(self, addr, value):
        success, error = self.modbus_service.write_coil(addr, value)
        self.root.after(0, self._update_write_coil_status, success, error)

    def _update_write_coil_status(self, success, error):
        if error:
            self.write_coil_status_label.config(text=f"Error: {error}", foreground="red")
        else:
            self.write_coil_status_label.config(text="Success", foreground="green")


    def write_register(self):
        if not self.modbus_service.is_connected:
            messagebox.showwarning("Warning", "Not connected to any server.")
            return
        addr = int(self.write_reg_addr_entry.get())
        value = int(self.write_reg_value_entry.get())
        self._execute_in_thread(self._write_register_thread, addr, value)

    def _write_register_thread(self, addr, value):
        success, error = self.modbus_service.write_register(addr, value)
        self.root.after(0, self._update_write_register_status, success, error)

    def _update_write_register_status(self, success, error):
        if error:
            self.write_reg_status_label.config(text=f"Error: {error}", foreground="red")
        else:
            self.write_reg_status_label.config(text="Success", foreground="green")


if __name__ == "__main__":
    root = tk.Tk()
    app = ModbusForgeApp(root)
    root.mainloop()

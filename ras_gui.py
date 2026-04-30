import tkinter as tk
from gpiozero import RotaryEncoder, Button
import subprocess

# -----------------------------
# GPIO SETUP
# -----------------------------
button = Button(13, bounce_time=0.15)

class App:
	def __init__(self, root):
		self.root = root
		self.root.geometry("480x320")
		self.root.attributes('-fullscreen', True)
		self.root.after(300, self.enable_fullscreen)
		self.root.configure(bg="#2E2E2E")
		self.root.bind("<Map>", lambda e: self.root.attributes('-fullscreen', True))
		self.root.bind("<Escape>", lambda e: self.root.destroy())
		self.root.config(cursor="none")

		self.frames = {}
		self.current_index = 0
		self.freq_index = 0

		self.menu_options = [
			"Setup",
			"Calibration",
			"Select Frequency",
			"Start Sensor",
			"Data Output",
			"Save",
			"Exit"
		]
		self.encoder = RotaryEncoder(a=5, b=6, max_steps=len(self.menu_options)-1, wrap=False, bounce_time=0.002)
		self.encoder.steps = 0

		self.frequency_options = [
			"1 Hz",
			"5 Hz",
			"10 Hz",
			"15 Hz",
			"50 Hz", 
			"Back"
		]

		self.run_options = [
			"30 min",
			"1 hour",
			"2 hours",
			"4 hours",
			"8 hours",
			"Custom Time",
			"Back"
		]
		self.run_index = 0

		# Custom screen variables 
		self.custom_time = 30
		self.custom_time_active = False
		self.custom_time_index = 0

		self.run_time_values = {
			"30 min" : 30,
			"1 hour" : 60,
			"2 hours": 120,
			"4 hours": 240,
			"8 hours": 480
		}
		
		self.calibration_options = [
			"Start Calibration",
			"Reset Calibration",
			"Back"
		]
		self.cal_index = 0

		self.data_options = ["Refresh", "Back"]
		self.data_index = 0

		self.setup_options = ["Confirm Setup", "Back"]
		self.setup_index = 0
	
		self.shutdown_options = ["Yes", "No"]
		self.shutdown_index = 1

		# Create all screens
		self.create_home_screen()

		# Show Home screen 
		self.show_frame("Home")
		
		# Create Customized Screens 
		self.create_frequency_screen()
		self.create_save_screen()
		self.create_run_screen()
		self.create_custom_time_screen()
		self.create_setup_screen()
		self.create_calibration_screen()
		self.create_data_output_screen()
		self.create_shutdown_screen()
	
		# Encoder events
		self.encoder.when_rotated = lambda: self.root.after(0, self.on_rotate)
		button.when_pressed = lambda: self.root.after(0, self.on_select)

	def enable_fullscreen(self):
		self.root.attributes('-fullscreen', True)
		self.root.lift()
		self.root.focus_force()

	def shutdown_pi(self):
		self.show_shutdown_message()
		self.root.after(1000, self._do_shutdown)

	def _do_shutdown(self):
		self.root.destroy()
		subprocess.run(["systemctl", "poweroff"])

	# -----------------------------
	# CREATE CUSTOM SCREENS
	# -----------------------------

	# -----------------------------
	# CREATE HOME SCREEN
	# -----------------------------
	def create_home_screen(self):
		frame = tk.Frame(self.root, bg="#D3D3D3")
		self.frames["Home"] = frame

		title = tk.Label(frame, text="Home", font=("Arial", 20), bg="#D3D3D3")
		title.pack(pady=5)

		self.buttons = []

		for i, option in enumerate(self.menu_options):
			btn = tk.Label(frame,text=option,font=("Arial", 16),bg="#111111",fg="white",pady=12)
			btn.pack(fill="x", padx=10, pady=3)
			btn.bind("<Button-1>", lambda e, i=i: self.touch_select(i))
			self.buttons.append(btn)

	# -----------------------------
	# CREATE SETUP SCREEN
	# -----------------------------
	def create_setup_screen(self):
		frame = tk.Frame(self.root, bg="#D3D3D3")
		self.frames["Setup"] = frame
        
		title = tk.Label(frame, text="Setup Sensor", font=("Arial", 20), bg="#D3D3D3")
		title.pack(pady=5)
        
		self.setup_status_label = tk.Label(
			frame,
			text="Checking sensor...",
			font=("Arial", 14),
			bg='#D3D3D3',
			fg="black"
		)
		self.setup_status_label.pack(pady=10)
		# Simulated instructions
		instructions = tk.Label(
			frame,
			text="Place sensor on flat surface\nPress button when ready",
			font=("Arial", 12),
			bg="#D3D3D3"
		)
		instructions.pack(pady=5)

		self.setup_buttons = []

		for i, option in enumerate(self.setup_options):
			btn = tk.Label(frame, text=option, font=("Arial", 16),bg="#111111", fg="white", pady=12)
			btn.pack(fill="x", padx=10, pady=3)
			btn.bind("<Button-1>", lambda e, i=i: self.select_setup(i))
			self.setup_buttons.append(btn)

		
	# -----------------------------
	# CREATE FREQUENCY SCREEN
	# -----------------------------
	def create_frequency_screen(self):
		frame = tk.Frame(self.root, bg="#D3D3D3")
		self.frames["Select Frequency"] = frame
		
		title = tk.Label(frame, text="Select Frequency", font=("Arial", 20), bg="#D3D3D3")
		title.pack(pady=5)
		
		self.freq_status_label = tk.Label(frame, text = "Selected Frequency: None", font=("Arial", 14), bg = '#D3D3D3', fg="black")
		self.freq_status_label.pack(pady=5)

		self.freq_buttons = []

		for i, option in enumerate(self.frequency_options):
			btn = tk.Label(frame,text=option,font=("Arial", 16),bg="#111111",fg="white",pady=12)
			btn.pack(fill="x", padx=10, pady=3)
			btn.bind("<Button-1>", lambda e, i=i: self.select_frequency(i))
			self.freq_buttons.append(btn)


	# -----------------------------
	# CREATE CALIBRATION SCREEN
	# -----------------------------
	def create_calibration_screen(self):
		frame = tk.Frame(self.root, bg="#D3D3D3")
		self.frames["Calibration"] = frame
        
		title = tk.Label(frame, text="Calibration", font=("Arial", 20), bg="#D3D3D3")
		title.pack(pady=5)

		self.cal_status = tk.Label(
			frame,
			text="Not Calibrated",
			font=("Arial", 14),
			bg="#D3D3D3"
		)
		self.cal_status.pack(pady=10)

		self.cal_buttons = []

		for i, option in enumerate(self.calibration_options):
			btn = tk.Label(frame, text=option, font=("Arial", 16), bg="#111111", fg="white", pady=12)
			btn.pack(fill="x", padx=10, pady=3)
			btn.bind("<Button-1>", lambda e, i=i: self.select_calibration(i))
			self.cal_buttons.append(btn)


	# -----------------------------
	# CREATE RUN SCREEN
	# -----------------------------
	def create_run_screen(self):
		frame = tk.Frame(self.root, bg="#D3D3D3")
		self.frames["Start Sensor"] = frame
		
		title = tk.Label(frame, text="Start Sensor", font=("Arial", 20), bg="#D3D3D3")
		title.pack(pady=5)
		
		self.run_status_label = tk.Label(frame, text = "Selected Time: None", font=("Arial", 14), bg = '#D3D3D3', fg="black")
		self.run_status_label.pack(pady=5)

		self.run_buttons = []

		for i, option in enumerate(self.run_options):
			btn = tk.Label(frame,text=option,font=("Arial", 16),bg="#111111",fg="white",pady=12)
			btn.pack(fill="x", padx=10, pady=3)
			btn.bind("<Button-1>", lambda e, i=i: self.select_run_option(i))
			self.run_buttons.append(btn)
			

	# -----------------------------
	# CREATE DATA OUTPUT SCREEN
	# -----------------------------
	def create_data_output_screen(self):
		frame = tk.Frame(self.root, bg="#D3D3D3")
		self.frames["Data Output"] = frame

		title = tk.Label(frame, text="Data Output", font=("Arial", 20), bg="#D3D3D3")
		title.pack(pady=5)

		self.data_label = tk.Label(
			frame,
 			text="No Data Yet",
			font=("Arial", 16),
			bg="#D3D3D3"
		)
		self.data_label.pack(pady=20)

		self.data_buttons = []

		for i, option in enumerate(self.data_options):
			btn = tk.Label(frame, text=option, font=("Arial", 16),bg="#111111", fg="white", pady=12)
			btn.pack(fill="x", padx=10, pady=3)
			btn.bind("<Button-1>", lambda e, i=i: self.select_data_option(i))
			self.data_buttons.append(btn)


	# -----------------------------
	# CREATE CUSTOM TIME SCREEN
	# -----------------------------
	def create_custom_time_screen(self):
		frame = tk.Frame(self.root, bg="white")
		self.frames["Custom Time"] = frame

		self.custom_label = tk.Label(
			frame,
			text="30 min",
			font=("Arial", 30),
			fg="white",
			bg="#2E2E2E"
    		)
		self.custom_label.pack(pady=40)

		hint = tk.Label(
			frame,
			text="Rotate = change time\nPress = confirm",
			font=("Arial", 14),
			fg="white",
			bg="#1976D2"
		)
		hint.pack()


	# -----------------------------
	# CREATE SAVE SCREEN
	# -----------------------------
	def create_save_screen(self):
		frame = tk.Frame(self.root, bg="white")
		self.frames["Save"] = frame

		label = tk.Label(frame, text="Data Successfully Saved!", font=("Arial", 20),fg = "black", bg="white")
		label.pack(pady=5)
		
		ok_button = tk.Label(frame, text = "Exit", font=("Arial", 16), bg='#1976D2', fg="white", padx = 20, pady=10)
		ok_button.pack()

		ok_button.bind("<Button-1>", lambda e:self.show_frame("Home"))


	# -----------------------------
	# CREATE SHUTDOWN SCREEN
	# -----------------------------
	def create_shutdown_screen(self):
		frame = tk.Frame(self.root, bg="white")
		self.frames["Shutdown"] = frame

		label = tk.Label(frame, text="Are you sure you want to shutdown?", font=("Arial", 20),fg = "black", bg="white")
		label.pack(pady=40)

		self.shutdown_buttons = []

		for i, option in enumerate(self.shutdown_options):
			btn = tk.Label(frame, text=option, font=("Arial", 16), bg="#111111", fg="white",pady=12)
			btn.pack(fill="x", padx=20, pady=10)
			btn.bind("<Button-1>", lambda e, i=i: self.select_shutdown(i))
			self.shutdown_buttons.append(btn)

	# Show the shutdown message 
	def show_shutdown_message(self):
		frame = tk.Frame(self.root, bg="black")
		self.frames["ShutdownLoading"] = frame

		label = tk.Label(
			frame,
			text="Shutting down...",
			font=("Arial", 20),
			fg="white",
			bg="black"
		)
		label.pack(expand=True)

		self.show_frame("ShutdownLoading")

	# -----------------------------
	# ENCODER SELECTION OPTIONS
	# -----------------------------

	# START SENSOR FRAME
	def select_run_option(self, index):
		self.run_index = index
		self.update_run_selection()
		option = self.run_options[index]

		if option == "Back":
			self.show_frame("Home")
		elif option == "Custom Time":
			self.show_custom_input()
		else:
			minutes = self.run_time_values.get(option)
			self.run_status_label.config(text = f"Running for {option} ({minutes} min)")

	# DATA OUTPUT FRAME 
	def select_data_option(self, index):
		self.data_index = index
		self.update_data_selection()

		option = self.data_options[index]

		if option == "Refresh":
			self.update_data_display()
		elif option == "Back":
			self.show_frame("Home")

	# SELECT FREQUENCY FRAME 
	def select_frequency(self, index):
		self.update_frequency_selection()
		option = self.frequency_options[index]
		
		if option == "Back":
			self.show_frame("Home")
		else:
			self.freq_status_label.config(text=f"Selected Frequency: {option}")

	# CALIBRATION FRAME 		
	def select_calibration(self, index):
		self.cal_index = index
		self.update_calibration_selection()

		option = self.calibration_options[index]

		if option == "Back":
			self.show_frame("Home")
		elif option == "Start Calibration":
			self.cal_status.config(text="Calibrating...")
			self.root.after(2000, lambda: self.cal_status.config(text="Calibration Complete ?"))
		elif option == "Reset Calibration":
			self.cal_status.config(text="Calibration Reset")

	# SETUP FRAME 
	def select_setup(self, index):
		self.setup_index = index
		self.update_setup_selection()

		option = self.setup_options[index]

		if option == "Confirm Setup":
			self.setup_status_label.config(text="Sensor Ready! ?")
		elif option == "Back":
			self.show_frame("Home")

	# SHUTDOWN FRAME 
	def select_shutdown(self, index):
		self.shutdown_index = index
		self.update_shutdown_selection()

		option = self.shutdown_options[index]

		if option == "Yes":
			self.shutdown_pi()
		elif option == "No":
			self.show_frame("Home")


	# -----------------------------
	# SWITCH SCREENS
	# -----------------------------
	def show_frame(self, name):
		for f in self.frames.values():
			f.pack_forget()

		self.frames[name].pack(fill="both", expand=True)

		if name == "Home":
			self.update_selection()
			self.encoder.steps = self.current_index

		elif name == "Select Frequency":
			self.encoder.steps = self.freq_index
			self.update_frequency_selection()

		elif name == "Start Sensor":
			self.encoder.steps = self.run_index
			self.update_run_selection()

		elif name == "Custom Time":
			self.encoder.steps = self.custom_time_index
			self.update_custom_time_display()

		elif name == "Calibration":
			self.encoder.steps = self.cal_index
			self.update_calibration_selection()

		elif name == "Data Output":
			self.encoder.steps = self.data_index
			self.update_data_selection()

		elif name == "Setup":
			self.encoder.steps = self.setup_index
			self.update_setup_selection()

		elif name == "Shutdown":
			self.shutdown_index = 1
			self.encoder.steps = self.shutdown_index
			self.update_shutdown_selection()
	

	# -----------------------------
	# UPDATE CUSTOM TIME DISPLAY
	# -----------------------------
	def update_custom_time_display(self):
		self.custom_label.config(text=f"{self.custom_time} min")

	# -----------------------------
	# UPDATE DATA DISPLAY
	# -----------------------------
	def update_data_display(self):
		import random
		value = round(random.uniform(0, 100), 2)
		self.data_label.config(text=f"Sensor Value: {value}")


	# UPDATE SELECTIONS ON ALL SCREENS
		
	# -----------------------------
	# UPDATE MENU SELECTION
	# -----------------------------
	def update_selection(self):
		for i, btn in enumerate(self.buttons):
			if i == self.current_index:
				btn.config(bg="#1976D2")
			else:
				btn.config(bg="#111111")

	# -----------------------------
	# UPDATE FREQUENCY SELECTION
	# -----------------------------
	def update_frequency_selection(self):
		for i, btn in enumerate(self.freq_buttons):
			if i == self.freq_index:
				btn.config(bg="#1976D2")
			else:
				btn.config(bg="#111111")

	# -----------------------------
	# UPDATE RUN SELECTION
	# -----------------------------
	def update_run_selection(self):
		for i, btn in enumerate(self.run_buttons):
			if i == self.run_index:
				btn.config(bg="#1976D2")
			else:
				btn.config(bg="#111111")

	# -----------------------------
	# UPDATE CALIBRATION SELECTION
	# -----------------------------
	def update_calibration_selection(self):
		for i, btn in enumerate(self.cal_buttons):
			if i == self.cal_index:
				btn.config(bg="#1976D2")
			else:
				btn.config(bg="#111111")

	# -----------------------------
	# UPDATE DATA SELECTION
	# -----------------------------
	def update_data_selection(self):
		for i, btn in enumerate(self.data_buttons):
			if i == self.data_index:
				btn.config(bg="#1976D2")
			else:
				btn.config(bg="#111111")

	# -----------------------------
	# UPDATE SETUP SELECTION
	# -----------------------------
	def update_setup_selection(self):
		for i, btn in enumerate(self.setup_buttons):
			if i == self.setup_index:
				btn.config(bg="#1976D2")
			else:
				btn.config(bg="#111111")

	# -----------------------------
	# UPDATE SHUTDOWN SELECTION
	# -----------------------------
	def update_shutdown_selection(self):
		for i, btn in enumerate(self.shutdown_buttons):
			if i == self.shutdown_index:
				btn.config(bg="#1976D2")
			else:
				btn.config(bg="#111111")


	# -----------------------------
	# ENCODER ROTATION
	# -----------------------------
	def on_rotate(self):
		if self.frames["Home"].winfo_ismapped():
			self.current_index = max(0, min(self.encoder.steps, len(self.menu_options) - 1))
			self.encoder.steps = self.current_index
			self.update_selection()

		elif self.frames["Select Frequency"].winfo_ismapped():
			self.freq_index = self.encoder.steps
			self.freq_index = max(0, min(self.freq_index, len(self.frequency_options)-1))
			self.update_frequency_selection()

		elif self.frames["Start Sensor"].winfo_ismapped():
			self.run_index = self.encoder.steps
			self.run_index = max(0, min(self.run_index, len(self.run_options)-1))
			self.update_run_selection()

		elif self.frames["Custom Time"].winfo_ismapped():
			if self.encoder.steps > self.custom_time_index:
				self.custom_time += 10
			elif self.encoder.steps < self.custom_time_index:
				self.custom_time -= 10
			self.custom_time = max(10, min(self.custom_time, 1440))
			self.custom_time_index = self.encoder.steps
			self.update_custom_time_display()

		elif self.frames["Calibration"].winfo_ismapped():
			self.cal_index = self.encoder.steps
			self.cal_index = max(0, min(self.cal_index, len(self.calibration_options)-1))
			self.encoder.steps = self.cal_index
			self.update_calibration_selection()

		elif self.frames["Data Output"].winfo_ismapped():
			self.data_index = self.encoder.steps
			self.data_index = max(0, min(self.data_index, len(self.data_options)-1))
			self.encoder.steps = self.data_index 
			self.update_data_selection()

		elif self.frames["Setup"].winfo_ismapped():
			self.setup_index = self.encoder.steps
			self.setup_index = max(0, min(self.setup_index, len(self.setup_options)-1))
			self.encoder.steps = self.setup_index
			self.update_setup_selection()
		
		elif self.frames["Shutdown"].winfo_ismapped():
			self.shutdown_index = self.encoder.steps
			self.shutdown_index = max(0, min(self.shutdown_index, len(self.shutdown_options)-1))
			self.encoder.steps = self.shutdown_index
			self.update_shutdown_selection()


	# -----------------------------
	# SELECT (BUTTON PRESS)
	# -----------------------------
	def on_select(self):
		if self.frames["Home"].winfo_ismapped():
			self.handle_selection(self.current_index)

		elif self.frames["Select Frequency"].winfo_ismapped():
			self.select_frequency(self.freq_index)

		elif self.frames["Save"].winfo_ismapped():
			self.show_frame("Home")

		elif self.frames["Start Sensor"].winfo_ismapped():
			self.select_run_option(self.run_index)

		elif self.frames["Custom Time"].winfo_ismapped():
			self.custom_time_active = False
			self.run_status_label.config(text=f"Running {self.custom_time} min (custom)")
			self.show_frame("Start Sensor")

		elif self.frames["Calibration"].winfo_ismapped():
			self.select_calibration(self.cal_index)

		elif self.frames["Data Output"].winfo_ismapped():
			self.select_data_option(self.data_index)

		elif self.frames["Setup"].winfo_ismapped():
			self.select_setup(self.setup_index)

		elif self.frames["Shutdown"].winfo_ismapped():
			self.select_shutdown(self.shutdown_index)
		

	# -----------------------------
	# TOUCH SELECT
	# -----------------------------
	def touch_select(self, index):
		self.current_index = index
		self.update_selection()
		self.handle_selection(index)

	# -----------------------------
	# HANDLE MENU ACTION
	# -----------------------------
	def handle_selection(self, index):
		option = self.menu_options[index]

		if option == "Exit":
			self.show_frame("Shutdown")
		elif option == "Select Frequency":
			self.show_frame("Select Frequency")
		elif option == "Save":
			self.show_frame("Save")
		elif option == "Start Sensor":
			self.show_frame("Start Sensor")
		else:
			self.show_frame(option)

	# CUSTOM INPUT FRAME 
	def show_custom_input(self):
		self.show_frame("Custom Time")

		self.custom_time = 30
		self.update_custom_time_display()

		self.custom_time_active = True



# -----------------------------
# RUN APP
# -----------------------------
root = tk.Tk()
app = App(root)
root.mainloop()

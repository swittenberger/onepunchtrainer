import json
import os
import datetime
import tkinter as tk
from tkinter import ttk

DATA_FILE = os.path.expanduser("~/.onepunchman_tracker.json")

GOALS = {
    "pushups": 100,
    "situps": 100,
    "squats": 100,
    "run_km": 10.0
}


def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            raw_data = json.load(f)
        return {datetime.date.fromisoformat(k): v for k, v in raw_data.items()}
    return {}


def save_data(data):
    raw_data = {k.isoformat(): v for k, v in data.items()}
    with open(DATA_FILE, "w") as f:
        json.dump(raw_data, f, indent=4)


def calculate_stats(data):
    if not data:
        return {"total_days": 0, "completed_days": 0, "current_streak": 0}

    sorted_dates = sorted(data.keys())
    total_days = len(sorted_dates)
    completed_days = sum(
        1 for entry in data.values() if all(entry[k] >= v for k, v in GOALS.items())
    )

    today = datetime.date.today()
    streak = 0
    current_date = today
    while current_date in data and all(data[current_date][k] >= v for k, v in GOALS.items()):
        streak += 1
        current_date -= datetime.timedelta(days=1)

    return {
        "total_days": total_days,
        "completed_days": completed_days,
        "current_streak": streak
    }


class WorkoutTrackerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("One Punch Man Workout Tracker")
        self.data = load_data()

        # Main frame
        main_frame = ttk.Frame(root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Buttons
        ttk.Button(main_frame, text="Log Today's Workout", command=self.log_workout).grid(row=0, column=0, pady=5)
        ttk.Button(main_frame, text="View History", command=self.view_history).grid(row=1, column=0, pady=5)
        ttk.Button(main_frame, text="View Stats", command=self.view_stats).grid(row=2, column=0, pady=5)
        ttk.Button(main_frame, text="Exit", command=root.quit).grid(row=3, column=0, pady=5)

        # Treeview for data table
        self.tree = ttk.Treeview(main_frame, columns=('Date', 'Pushups', 'situps', 'squats', 'run'), show='headings')
        self.tree.heading('Date', text='Date')
        self.tree.heading('Pushups', text='Pushups')
        self.tree.heading('situps', text='situps')
        self.tree.heading('squats', text='squats')
        self.tree.heading('run', text='run')
        vsb = ttk.Scrollbar(main_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        self.tree.grid(row=0, column=1, rowspan=4, sticky=(tk.N, tk.S, tk.E, tk.W))
        vsb.grid(row=0, column=2, rowspan=4, sticky=(tk.N, tk.S))

        # Initial population
        self.view_history()

        # Center the main window
        self.center_window(self.root)

    def center_window(self, window):
        window.update_idletasks()
        width = window.winfo_width()
        height = window.winfo_height()
        x = (window.winfo_screenwidth() // 2) - (width // 2)
        y = (window.winfo_screenheight() // 2) - (height // 2)
        window.geometry(f"{width}x{height}+{x}+{y}")

    def show_message(self, title, message):
        msg_window = tk.Toplevel(self.root)
        msg_window.title(title)
        ttk.Label(msg_window, text=message, padding="10").pack()
        ttk.Button(msg_window, text="OK", command=msg_window.destroy).pack(pady=5)
        msg_window.transient(self.root)
        msg_window.grab_set()
        self.center_window(msg_window)
        self.root.wait_window(msg_window)

    def log_workout(self):
        log_window = tk.Toplevel(self.root)
        log_window.title("Log Workout")

        ttk.Label(log_window, text="Push-ups:").grid(row=0, column=0, padx=5, pady=5)
        pushups_entry = ttk.Entry(log_window)
        pushups_entry.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(log_window, text="Sit-ups:").grid(row=1, column=0, padx=5, pady=5)
        situps_entry = ttk.Entry(log_window)
        situps_entry.grid(row=1, column=1, padx=5, pady=5)

        ttk.Label(log_window, text="Squats:").grid(row=2, column=0, padx=5, pady=5)
        squats_entry = ttk.Entry(log_window)
        squats_entry.grid(row=2, column=1, padx=5, pady=5)

        ttk.Label(log_window, text="Run (km):").grid(row=3, column=0, padx=5, pady=5)
        run_entry = ttk.Entry(log_window)
        run_entry.grid(row=3, column=1, padx=5, pady=5)

        def submit():
            try:
                pushups = int(pushups_entry.get())
                situps = int(situps_entry.get())
                squats = int(squats_entry.get())
                run_km = float(run_entry.get())

                today = datetime.date.today()
                self.data[today] = {
                    "pushups": pushups,
                    "situps": situps,
                    "squats": squats,
                    "run_km": run_km
                }
                save_data(self.data)
                log_window.destroy()
                self.show_message("Success", f"Workout logged for {today}")
                self.view_history()  # Refresh table after logging
            except ValueError:
                self.show_message("Error", "Invalid input. Please enter numbers.")

        ttk.Button(log_window, text="Submit", command=submit).grid(row=4, column=0, columnspan=2, pady=5)

        log_window.transient(self.root)
        log_window.grab_set()
        self.center_window(log_window)

    def view_history(self):
        for i in self.tree.get_children():
            self.tree.delete(i)
        if not self.data:
            return
        sorted_dates = sorted(self.data.keys())
        for date in sorted_dates:
            entry = self.data[date]
            values = (str(date), entry['pushups'], entry['situps'], entry['squats'], entry['run_km'])
            self.tree.insert('', 'end', values=values)

    def view_stats(self):
        stats = calculate_stats(self.data)
        message = f"Total logged days: {stats['total_days']}\nFully completed days: {stats['completed_days']}\nCurrent streak: {stats['current_streak']} days"
        self.show_message("Stats", message)


if __name__ == "__main__":
    root = tk.Tk()
    app = WorkoutTrackerApp(root)
    root.mainloop()
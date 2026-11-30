
import tkinter as tk
import threading
import queue

from pathlib import Path
from tkinter import ttk, filedialog, messagebox

from core.baseline import create_baseline
from core.integrity_checker import check_integrity
from core.logger import log_info, log_warning, log_error


class FileIntegrityMonitor:

    def __init__(self, root):
        self.root = root
        self.root.title("File Integrity Monitor")
        self.root.geometry("1000x750")
        self.root.minsize(800, 650)

        self.selected_folder = ""
        self.baseline_path = "data/baseline.json"

        self.is_scanning = False
        self.scan_queue = queue.Queue()

        self.setup_ui()

        log_info("File Integrity Monitor application started.")

        self.root.protocol("WM_DELETE_WINDOW", self.close_application)

    def setup_ui(self):

        main_frame = ttk.Frame(self.root, padding=20)
        main_frame.pack(fill="both", expand=True)

        # Header
        ttk.Label(
            main_frame,
            text="File Integrity Monitor",
            font=("Segoe UI", 22, "bold")
        ).pack(anchor="w")

        ttk.Label(
            main_frame,
            text="Monitor your files and detect unauthorized changes."
        ).pack(anchor="w", pady=(5, 20))

        # Folder selection
        folder_frame = ttk.LabelFrame(
            main_frame,
            text="Folder Monitoring",
            padding=15
        )
        folder_frame.pack(fill="x", pady=10)

        self.folder_label = ttk.Label(
            folder_frame,
            text="No folder selected"
        )
        self.folder_label.pack(
            side="left",
            fill="x",
            expand=True
        )

        self.select_button = ttk.Button(
            folder_frame,
            text="Select Folder",
            command=self.select_folder
        )
        self.select_button.pack(side="right")

        # Action buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill="x", pady=15)

        self.baseline_button = ttk.Button(
            button_frame,
            text="Create Baseline",
            command=self.create_baseline
        )
        self.baseline_button.pack(side="left", padx=(0, 10))

        self.scan_button = ttk.Button(
            button_frame,
            text="Scan Files",
            command=self.scan_files
        )
        self.scan_button.pack(side="left")

        self.progress = ttk.Progressbar(
            button_frame,
            mode="indeterminate",
            length=150
        )
        self.progress.pack(side="right", padx=10)

        self.scan_status = ttk.Label(
            main_frame,
            text="Ready"
        )
        self.scan_status.pack(anchor="w", pady=(0, 10))

        # Summary dashboard
        summary_frame = ttk.LabelFrame(
            main_frame,
            text="Scan Summary",
            padding=10
        )
        summary_frame.pack(fill="x", pady=10)

        self.summary_labels = {}

        summary_items = [
            ("total", "Total Files"),
            ("unchanged", "Unchanged"),
            ("modified", "Modified"),
            ("added", "Added"),
            ("deleted", "Deleted"),
            ("errors", "Errors")
        ]

        for index, (key, title) in enumerate(summary_items):

            card = ttk.Frame(
                summary_frame,
                padding=8,
                relief="ridge"
            )

            card.grid(
                row=0,
                column=index,
                padx=5,
                pady=5,
                sticky="nsew"
            )

            summary_frame.columnconfigure(
                index,
                weight=1
            )

            ttk.Label(
                card,
                text=title,
                font=("Segoe UI", 9)
            ).pack()

            value_label = ttk.Label(
                card,
                text="0",
                font=("Segoe UI", 18, "bold")
            )
            value_label.pack(pady=5)

            self.summary_labels[key] = value_label

        # Results table
        results_frame = ttk.LabelFrame(
            main_frame,
            text="Integrity Monitoring Results",
            padding=10
        )
        results_frame.pack(
            fill="both",
            expand=True,
            pady=10
        )

        columns = ("file", "status")

        self.tree = ttk.Treeview(
            results_frame,
            columns=columns,
            show="headings"
        )

        self.tree.heading("file", text="File Name")
        self.tree.heading("status", text="Integrity Status")

        self.tree.column("file", width=600)
        self.tree.column("status", width=180)

        scrollbar = ttk.Scrollbar(
            results_frame,
            orient="vertical",
            command=self.tree.yview
        )

        self.tree.configure(
            yscrollcommand=scrollbar.set
        )

        self.tree.pack(
            side="left",
            fill="both",
            expand=True
        )

        scrollbar.pack(
            side="right",
            fill="y"
        )

        # Status colors
        self.tree.tag_configure(
            "unchanged",
            foreground="green"
        )

        self.tree.tag_configure(
            "modified",
            foreground="orange"
        )

        self.tree.tag_configure(
            "added",
            foreground="blue"
        )

        self.tree.tag_configure(
            "deleted",
            foreground="red"
        )

        self.tree.tag_configure(
            "error",
            foreground="purple"
        )

        # Footer
        ttk.Label(
            main_frame,
            text="FIM Version 1.0 | SHA-256 Integrity Monitoring"
        ).pack(anchor="e", pady=(10, 0))

    def reset_summary(self):

        for label in self.summary_labels.values():
            label.config(text="0")

    def update_summary(self, report):

        counts = {
            "total": report["total_files"],
            "unchanged": 0,
            "modified": 0,
            "added": 0,
            "deleted": 0,
            "errors": len(report["errors"])
        }

        for item in report["results"]:

            status = item["status"].lower()

            if status in counts:
                counts[status] += 1

        for key, value in counts.items():

            self.summary_labels[key].config(
                text=str(value)
            )

    def clear_results(self):

        for item in self.tree.get_children():
            self.tree.delete(item)

    def set_controls_state(self, enabled):

        state = "normal" if enabled else "disabled"

        self.select_button.config(state=state)
        self.baseline_button.config(state=state)
        self.scan_button.config(state=state)

    def select_folder(self):

        if self.is_scanning:
            return

        folder = filedialog.askdirectory(
            title="Select a Folder to Monitor"
        )

        if folder:

            self.selected_folder = folder

            self.folder_label.config(
                text=folder
            )

            self.clear_results()
            self.reset_summary()

            self.scan_status.config(
                text="Folder selected. Ready."
            )

            log_info(
                f"Monitoring folder selected: {folder}"
            )

    def create_baseline(self):

        if self.is_scanning:
            return

        if not self.selected_folder:

            messagebox.showwarning(
                "No Folder Selected",
                "Please select a folder first."
            )
            return

        if Path(self.baseline_path).exists():

            confirm = messagebox.askyesno(
                "Replace Baseline?",
                "Creating a new baseline will replace "
                "the previous trusted baseline.\n\n"
                "Do you want to continue?"
            )

            if not confirm:
                return

        try:

            log_info(
                f"Baseline creation started for: {self.selected_folder}"
            )

            result = create_baseline(
                self.selected_folder,
                self.baseline_path
            )

            log_info(
                f"Baseline created successfully. "
                f"Files saved: {result['total_files']}"
            )

            for filename in result["failed_files"]:

                log_warning(
                    f"Could not include file in baseline: {filename}"
                )

            self.clear_results()
            self.reset_summary()

            self.scan_status.config(
                text="New baseline created successfully."
            )

            messagebox.showinfo(
                "Baseline Created",
                f"Baseline created successfully!\n\n"
                f"Files saved: {result['total_files']}\n"
                f"Failed files: {len(result['failed_files'])}\n\n"
                f"Location: {result['baseline_path']}"
            )

        except (ValueError, OSError) as error:

            log_error(
                f"Baseline creation failed: {error}"
            )

            messagebox.showerror(
                "Baseline Error",
                str(error)
            )

    def scan_files(self):

        if self.is_scanning:
            return

        if not self.selected_folder:

            messagebox.showwarning(
                "No Folder Selected",
                "Please select a folder first."
            )
            return

        while not self.scan_queue.empty():

            try:
                self.scan_queue.get_nowait()

            except queue.Empty:
                break

        self.is_scanning = True

        self.set_controls_state(False)

        self.progress.start(10)

        self.scan_status.config(
            text="Scanning files in the background..."
        )

        log_info(
            f"File integrity scan started for: {self.selected_folder}"
        )

        scan_thread = threading.Thread(
            target=self.run_scan,
            args=(
                self.selected_folder,
                self.baseline_path
            ),
            daemon=True
        )

        scan_thread.start()

        self.root.after(
            100,
            self.process_scan_queue
        )

    def run_scan(self, folder, baseline):

        try:

            report = check_integrity(
                folder,
                baseline
            )

            self.scan_queue.put(
                ("success", report)
            )

        except Exception as error:

            self.scan_queue.put(
                ("failure", error)
            )

    def process_scan_queue(self):

        try:

            result_type, result = self.scan_queue.get_nowait()

        except queue.Empty:

            if self.root.winfo_exists():

                self.root.after(
                    100,
                    self.process_scan_queue
                )

            return

        self.progress.stop()

        self.is_scanning = False

        self.set_controls_state(True)

        if result_type == "failure":

            log_error(
                f"File integrity scan failed: {result}"
            )

            self.scan_status.config(
                text="Scan failed."
            )

            messagebox.showerror(
                "Scan Error",
                str(result)
            )

            return

        report = result

        self.clear_results()

        for item in report["results"]:

            status = item["status"]
            filename = item["file"]

            self.tree.insert(
                "",
                "end",
                values=(filename, status),
                tags=(status.lower(),)
            )

            if status != "UNCHANGED":

                log_warning(
                    f"{status}: {filename}"
                )

        # Display unreadable files
        for filename in report["errors"]:

            self.tree.insert(
                "",
                "end",
                values=(filename, "ERROR"),
                tags=("error",)
            )

            log_error(
                f"Could not scan file: {filename}"
            )

        self.update_summary(report)

        changes = sum(
            1
            for item in report["results"]
            if item["status"] != "UNCHANGED"
        )

        error_count = len(report["errors"])

        log_info(
            f"Scan completed. "
            f"Files scanned: {report['total_files']}. "
            f"Changes detected: {changes}. "
            f"Errors: {error_count}"
        )

        self.scan_status.config(
            text=(
                f"Scan completed | "
                f"Files: {report['total_files']} | "
                f"Changes: {changes} | "
                f"Errors: {error_count}"
            )
        )

        if changes > 0:

            change_details = "\n".join(
                f"{item['status']}: {item['file']}"
                for item in report["results"]
                if item["status"] != "UNCHANGED"
            )

            log_warning(
                f"SECURITY ALERT: {changes} file change(s) detected."
            )

            messagebox.showwarning(
                "Security Alert - File Changes Detected!",
                f"Potential file changes detected!\n\n"
                f"{change_details}\n\n"
                f"Files scanned: {report['total_files']}\n"
                f"Errors: {error_count}"
            )

        elif error_count > 0:

            messagebox.showwarning(
                "Scan Completed with Errors",
                f"No file changes were detected among readable files.\n\n"
                f"Files scanned: {report['total_files']}\n"
                f"Unreadable files: {error_count}"
            )

        else:

            messagebox.showinfo(
                "Scan Complete",
                f"No file changes detected!\n\n"
                f"Files scanned: {report['total_files']}\n"
                f"Errors: 0"
            )

    def close_application(self):

        if self.is_scanning:

            confirm = messagebox.askyesno(
                "Scan in Progress",
                "A scan is currently running.\n\n"
                "Close the application anyway?"
            )

            if not confirm:
                return

        log_info(
            "File Integrity Monitor application closed."
        )

        self.root.destroy()


if __name__ == "__main__":

    root = tk.Tk()

    app = FileIntegrityMonitor(root)

    root.mainloop()

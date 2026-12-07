
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

from config import FONT


class CheckInOut:

    def __init__(self, parent, app):
        self.parent = parent
        self.app = app

        self.build_check_in_out_tab()

    # -------------------- BUILD PAGE --------------------

    def build_check_in_out_tab(self):

        ttk.Label(
            self.parent,
            text="Check-in & Check-out",
            style="PageTitle.TLabel"
        ).pack(anchor="w", pady=(0, 5))

        ttk.Label(
            self.parent,
            text="Manage guest arrivals, departures and reservations.",
            style="Subtitle.TLabel"
        ).pack(anchor="w", pady=(0, 18))

        # Current Date and Time
        clock_frame = ttk.Frame(self.parent)
        clock_frame.pack(fill="x", pady=(0, 12))

        self.current_date_var = tk.StringVar()
        self.current_time_var = tk.StringVar()

        ttk.Label(
            clock_frame,
            textvariable=self.current_date_var,
            font=(FONT, 12, "bold")
        ).pack(side="left")

        ttk.Label(
            clock_frame,
            textvariable=self.current_time_var,
            font=(FONT, 12, "bold")
        ).pack(side="right")

        self.update_current_time()

        self.booking_notebook = ttk.Notebook(self.parent)
        self.booking_notebook.pack(fill="both", expand=True)

        self.records_page = ttk.Frame(self.booking_notebook)
        self.history_page = ttk.Frame(self.booking_notebook)

        self.booking_notebook.add(
            self.records_page,
            text="Booking Records"
        )
        self.booking_notebook.add(
            self.history_page,
            text="Booking History"
        )

        booking_columns = (
            "booking_date",
            "id",
            "guest",
            "room",
            "room_type",
            "nights",
            "cost",
            "check_in",
            "check_out",
            "status"
        )
        booking_headings = (
            "Booking Date",
            "Booking ID",
            "Guest Name",
            "Room Number",
            "Room Type",
            "Nights",
            "Total Cost (RM)",
            "Check-in",
            "Check-out",
            "Status"
        )
        booking_widths = (100, 75, 140, 65, 100, 60, 110, 145, 145, 85)

        self.check_tree = self.app.create_tree(
            self.records_page,
            booking_columns,
            booking_headings,
            booking_widths
        )

        self.history_tree = self.app.create_tree(
            self.history_page,
            booking_columns,
            booking_headings,
            booking_widths
        )

        # Action Buttons

        button_frame = ttk.Frame(self.records_page)

        button_frame.pack(
            fill="x",
            pady=15
        )

        ttk.Button(
            button_frame,
            text="Check-in",
            style="Accent.TButton",
            command=self.check_in
        ).pack(side="left", padx=(0, 10))

        ttk.Button(
            button_frame,
            text="Check-out",
            style="Accent.TButton",
            command=self.check_out
        ).pack(side="left", padx=(0, 10))

        ttk.Button(
            button_frame,
            text="Cancel Reservation",
            command=self.cancel_reservation
        ).pack(side="left")

        # Date Information



    def update_current_time(self):

        now = datetime.now()
        self.current_date_var.set(
            now.strftime("Current Date: %d/%m/%Y")
        )
        self.current_time_var.set(
            now.strftime("Time: %H:%M:%S")
        )
        self.parent.after(1000, self.update_current_time)

    # -------------------- GET SELECTED BOOKING --------------------

    def get_selected_booking(self):

        selected = self.check_tree.selection()

        if not selected:
            messagebox.showwarning(
                "No Selection",
                "Please select a booking record first."
            )
            return None

        booking_id = int(self.check_tree.set(selected[0], "id"))

        return self.app.find_booking(booking_id)

    # -------------------- CHECK-IN --------------------

    def check_in(self):

        booking = self.get_selected_booking()

        if not booking:
            return

        if booking["status"] != "Reserved":
            messagebox.showwarning(
                "Invalid Booking",
                "Only reserved bookings can check in."
            )
            return

        room = self.app.find_room(
            booking["room_number"]
        )

        if not room:
            messagebox.showerror(
                "Room Not Found",
                "The room associated with this booking does not exist."
            )
            return

        if room["status"] != "Reserved":
            messagebox.showerror(
                "Room Unavailable",
                "This room is not available for check-in."
            )
            return

        now = datetime.now()
        today = now.strftime("%d/%m/%Y")
        current_time = now.strftime("%H:%M:%S")

        booking["status"] = "Checked In"
        booking["check_in_date"] = today
        booking["check_in_time"] = current_time

        room["status"] = "Occupied"

        self.app.conn.commit()

        messagebox.showinfo(
            "Check-in Successful",
            f'{booking["guest_name"]} has checked in successfully.\n'
            f"Check-in Date: {today} {current_time}"
        )

        self.app.refresh_all()

    # -------------------- CHECK-OUT --------------------

    def check_out(self):

        booking = self.get_selected_booking()

        if not booking:
            return

        if booking["status"] != "Checked In":
            messagebox.showwarning(
                "Invalid Booking",
                "Only checked-in guests can check out."
            )
            return

        room = self.app.find_room(
            booking["room_number"]
        )

        if not room:
            messagebox.showerror(
                "Room Not Found",
                "The room associated with this booking does not exist."
            )
            return

        now = datetime.now()
        today = now.strftime("%d/%m/%Y")
        current_time = now.strftime("%H:%M:%S")

        booking["status"] = "Completed"
        booking["check_out_date"] = today
        booking["check_out_time"] = current_time

        room["status"] = "Available"

        self.app.conn.commit()

        messagebox.showinfo(
            "Check-out Successful",
            f'{booking["guest_name"]} has checked out successfully.\n'
            f"Check-out Date: {today} {current_time}"
        )

        self.app.refresh_all()

    # -------------------- CANCEL RESERVATION --------------------

    def cancel_reservation(self):

        booking = self.get_selected_booking()

        if not booking:
            return

        if booking["status"] != "Reserved":
            messagebox.showwarning(
                "Invalid Action",
                "Only reserved bookings can be cancelled."
            )
            return

        confirm = messagebox.askyesno(
            "Cancel Reservation",
            "Are you sure you want to cancel this reservation?"
        )

        if not confirm:
            return

        room = self.app.find_room(
            booking["room_number"]
        )

        booking["status"] = "Cancelled"

        if room and room["status"] == "Reserved":
            room["status"] = "Available"

        self.app.conn.commit()

        messagebox.showinfo(
            "Reservation Cancelled",
            "The reservation has been cancelled successfully."
        )

        self.app.refresh_all()

    # -------------------- REFRESH TABLE --------------------

    def refresh_check_tree(self):

        for tree in (self.check_tree, self.history_tree):
            for item in tree.get_children():
                tree.delete(item)

        bookings = sorted(
            self.app.conn.data["bookings"],
            key=lambda booking: (
                booking.get("scheduled_check_in_date", ""),
                booking["booking_id"]
            ),
            reverse=True
        )

        for booking in bookings:

            status = booking["status"]

            if status in ("Reserved", "Checked In"):
                target_tree = self.check_tree
            elif status in ("Cancelled", "Completed"):
                target_tree = self.history_tree
            else:
                continue

            check_in_datetime = "-"
            if booking.get("check_in_date") and booking.get("check_in_time"):
                check_in_datetime = (
                    f'{booking["check_in_date"]} {booking["check_in_time"]}'
                )

            check_out_datetime = "-"
            if booking.get("check_out_date") and booking.get("check_out_time"):
                check_out_datetime = (
                    f'{booking["check_out_date"]} {booking["check_out_time"]}'
                )

            room = self.app.find_room(booking["room_number"])
            room_type = booking.get("room_type")
            if room_type is None and room:
                room_type = room["room_type"]

            booking_date = booking.get("scheduled_check_in_date", "")
            try:
                booking_date = datetime.strptime(
                    booking_date,
                    "%Y-%m-%d"
                ).strftime("%d/%m/%Y")
            except ValueError:
                pass

            target_tree.insert(
                "",
                "end",
                values=(
                    booking_date,
                    booking["booking_id"],
                    booking["guest_name"],
                    booking["room_number"],
                    room_type or "",
                    booking["nights"],
                    f'{booking["total_cost"]:.2f}',
                    check_in_datetime,
                    check_out_datetime,
                    booking["status"]
                )
            )
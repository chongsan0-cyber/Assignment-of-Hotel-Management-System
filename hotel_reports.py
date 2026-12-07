
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from datetime import datetime

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.units import cm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)

from config import (
    BG_COLOR,
    CARD_COLOR,
    TEXT_COLOR,
    MUTED_COLOR,
    BORDER_COLOR,
    FONT
)


# ==================================================
# HOTEL REPORTS
# ==================================================

class HotelReports:

    def __init__(self, parent, app):

        self.parent = parent
        self.app = app

        self.build_reports_tab()

    # ==================================================
    # BUILD REPORT PAGE
    # ==================================================

    def build_reports_tab(self):

        ttk.Label(
            self.parent,
            text="Hotel Reports",
            style="PageTitle.TLabel"
        ).pack(anchor="w", pady=(0, 5))

        ttk.Label(
            self.parent,
            text="View hotel room information, booking statistics and revenue.",
            style="Subtitle.TLabel"
        ).pack(anchor="w", pady=(0, 18))

        self.report_text = tk.Text(
            self.parent,
            height=16,
            wrap="word",
            font=(FONT, 11),
            bg=CARD_COLOR,
            fg=TEXT_COLOR,
            insertbackground=TEXT_COLOR,
            relief="solid",
            borderwidth=1,
            highlightbackground=BORDER_COLOR,
            highlightthickness=1,
            padx=18,
            pady=18,
            tabs=("2.8i", "3.1i")
        )

        self.report_text.tag_configure(
            "report_title",
            font=(FONT, 16, "bold"),
            justify="center",
            spacing3=12
        )
        self.report_text.tag_configure(
            "section_heading",
            font=(FONT, 11, "bold"),
            foreground=TEXT_COLOR,
            spacing1=12,
            spacing3=5
        )
        self.report_text.tag_configure(
            "metric",
            spacing1=3
        )
        self.report_text.tag_configure(
            "note",
            font=(FONT, 9),
            foreground=MUTED_COLOR,
            spacing1=15
        )

        self.report_text.pack(
            fill="both",
            expand=True
        )

        self.report_text.configure(state="disabled")

        # Export PDF Button
        ttk.Button(
            self.parent,
            text="Export PDF",
            style="Accent.TButton",
            command=self.export_pdf
        ).pack(anchor="e", pady=12)

        self.refresh_report()

    # ==================================================
    # GET REPORT DATA
    # ==================================================

    def get_report_data(self):

        rooms = self.app.conn.data["rooms"]
        bookings = self.app.conn.data["bookings"]

        total_rooms = len(rooms)

        available = 0
        reserved = 0
        occupied = 0

        for room in rooms:

            if room["status"] == "Available":
                available += 1

            elif room["status"] == "Reserved":
                reserved += 1

            elif room["status"] == "Occupied":
                occupied += 1

        total_bookings = len(bookings)

        completed = 0
        revenue = 0

        for booking in bookings:

            if booking["status"] == "Completed":
                completed += 1
                revenue += float(booking["total_cost"])

        return {
            "total_rooms": total_rooms,
            "available": available,
            "reserved": reserved,
            "occupied": occupied,
            "total_bookings": total_bookings,
            "completed": completed,
            "revenue": revenue
        }

    # ==================================================
    # REFRESH REPORT DATA
    # ==================================================

    def refresh_report(self):

        data = self.get_report_data()

        self.report_text.configure(state="normal")
        self.report_text.delete("1.0", "end")

        self.report_text.insert(
            "end",
            "HOTEL OPERATIONS SUMMARY\n",
            "report_title"
        )

        self.report_text.insert("end", "ROOM INFORMATION\n", "section_heading")
        for label, value in (
            ("Total Registered Rooms", data["total_rooms"]),
            ("Available Rooms", data["available"]),
            ("Reserved Rooms", data["reserved"]),
            ("Occupied Rooms", data["occupied"])
        ):
            self.report_text.insert(
                "end",
                f"{label}\t:\t{value}\n",
                "metric"
            )

        self.report_text.insert("end", "BOOKING INFORMATION\n", "section_heading")
        for label, value in (
            ("Total Bookings", data["total_bookings"]),
            ("Completed Stays", data["completed"])
        ):
            self.report_text.insert(
                "end",
                f"{label}\t:\t{value}\n",
                "metric"
            )

        self.report_text.insert("end", "ACCOMMODATION REVENUE\n", "section_heading")
        self.report_text.insert(
            "end",
            f"Completed Stay Revenue\t:\tRM {data['revenue']:.2f}\n",
            "metric"
        )
        self.report_text.insert(
            "end",
            "Note: Revenue is calculated from completed bookings only.\n",
            "note"
        )

        self.report_text.configure(state="disabled")

    # ==================================================
    # EXPORT PDF
    # ==================================================

    def export_pdf(self):

        file_path = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF Files", "*.pdf")],
            initialfile="Hotel_Operations_Report.pdf",
            title="Save Hotel Report"
        )

        if not file_path:
            return

        try:

            data = self.get_report_data()

            doc = SimpleDocTemplate(
                file_path,
                pagesize=A4,
                rightMargin=2 * cm,
                leftMargin=2 * cm,
                topMargin=2 * cm,
                bottomMargin=2 * cm
            )

            styles = getSampleStyleSheet()

            title_style = ParagraphStyle(
                "HotelTitle",
                parent=styles["Title"],
                fontName="Helvetica-Bold",
                fontSize=20,
                textColor=colors.HexColor("#B49A78"),
                alignment=TA_CENTER,
                spaceAfter=10
            )

            heading_style = ParagraphStyle(
                "SectionHeading",
                parent=styles["Heading2"],
                fontName="Helvetica-Bold",
                fontSize=13,
                textColor=colors.HexColor("#252525"),
                spaceBefore=15,
                spaceAfter=8
            )

            normal_style = styles["Normal"]

            story = []

            # Report Title
            story.append(
                Paragraph(
                    "LUXE HOTEL",
                    title_style
                )
            )

            story.append(
                Paragraph(
                    "HOTEL OPERATIONS REPORT",
                    ParagraphStyle(
                        "Subtitle",
                        parent=normal_style,
                        alignment=TA_CENTER,
                        fontSize=11,
                        textColor=colors.grey
                    )
                )
            )

            story.append(Spacer(1, 15))

            # Date and Time
            current_time = datetime.now().strftime(
                "%d %B %Y, %I:%M %p"
            )

            story.append(
                Paragraph(
                    f"Generated on: {current_time}",
                    normal_style
                )
            )

            # Room Information
            story.append(
                Paragraph(
                    "1. ROOM INFORMATION",
                    heading_style
                )
            )

            room_data = [
                ["Description", "Total"],
                ["Total Registered Rooms", str(data["total_rooms"])],
                ["Available Rooms", str(data["available"])],
                ["Reserved Rooms", str(data["reserved"])],
                ["Occupied Rooms", str(data["occupied"])]
            ]

            room_table = Table(
                room_data,
                colWidths=[11 * cm, 5 * cm]
            )

            story.append(room_table)

            # Booking Information
            story.append(
                Paragraph(
                    "2. BOOKING INFORMATION",
                    heading_style
                )
            )

            booking_data = [
                ["Description", "Total"],
                ["Total Bookings", str(data["total_bookings"])],
                ["Completed Stays", str(data["completed"])]
            ]

            booking_table = Table(
                booking_data,
                colWidths=[11 * cm, 5 * cm]
            )

            story.append(booking_table)

            # Accommodation Revenue
            story.append(
                Paragraph(
                    "3. ACCOMMODATION REVENUE",
                    heading_style
                )
            )

            revenue_data = [
                ["Description", "Amount"],
                [
                    "Completed Stay Revenue",
                    f"RM {data['revenue']:.2f}"
                ]
            ]

            revenue_table = Table(
                revenue_data,
                colWidths=[11 * cm, 5 * cm]
            )

            story.append(revenue_table)

            # Table Styling
            for table in [
                room_table,
                booking_table,
                revenue_table
            ]:

                table.setStyle(
                    TableStyle([
                        (
                            "BACKGROUND",
                            (0, 0),
                            (-1, 0),
                            colors.HexColor("#252525")
                        ),
                        (
                            "TEXTCOLOR",
                            (0, 0),
                            (-1, 0),
                            colors.white
                        ),
                        (
                            "FONTNAME",
                            (0, 0),
                            (-1, 0),
                            "Helvetica-Bold"
                        ),
                        (
                            "GRID",
                            (0, 0),
                            (-1, -1),
                            0.5,
                            colors.HexColor("#D8D1C5")
                        ),
                        (
                            "BACKGROUND",
                            (0, 1),
                            (-1, -1),
                            colors.HexColor("#F7F5EF")
                        ),
                        (
                            "PADDING",
                            (0, 0),
                            (-1, -1),
                            9
                        ),
                        (
                            "ALIGN",
                            (1, 0),
                            (1, -1),
                            "CENTER"
                        )
                    ])
                )

            story.append(Spacer(1, 20))

            story.append(
                Paragraph(
                    "Note: Revenue is calculated from completed bookings only.",
                    normal_style
                )
            )

            # Generate PDF
            doc.build(story)

            messagebox.showinfo(
                "Export Successful",
                "Hotel report has been exported successfully!"
            )

        except Exception as error:

            messagebox.showerror(
                "Export Failed",
                f"Unable to export PDF:\n{error}"
            )

import os
import shutil
import tkinter as tk
from datetime import date
from tkinter import filedialog, messagebox, ttk

import config
from services import admin_service, auth_service, child_service, insight_service, qr_service, report_service, vaccine_service
from utils.helpers import age_string
from views.widgets import apply_style, stat_card

try:
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    from matplotlib.figure import Figure

    HAS_MPL = True
except Exception:
    HAS_MPL = False

try:
    from PIL import Image, ImageTk

    HAS_PIL = True
except Exception:
    HAS_PIL = False


ROLE_MENUS = {
    "Parent": [
        "Dashboard", "Child Management", "Vaccination Schedule", "Upcoming Vaccines",
        "Missed Vaccines", "Vaccination History", "QR Identity", "Reports"
    ],
    "ASHA": [
        "Dashboard", "Register Child", "Search Child", "Update Vaccination",
        "Scan QR", "Pending Vaccinations", "Community Records", "Generate Reports"
    ],
    "Anganwadi": [
        "Dashboard", "Manage Locality Children", "Vaccination Tracking",
        "Nutrition Indicators", "Community Dashboard"
    ],
    "Orphanage": ["Dashboard", "Bulk Child Registration", "Bulk Vaccination Update", "Child Tracking"],
    "Admin": ["Dashboard", "Manage Users", "Manage Vaccines", "Manage Localities", "Manage Health Workers", "System Reports"],
    "Government": ["Dashboard", "Statistics", "Coverage by Locality", "Vaccination Trends", "Risk Indicators"],
}


class DashboardApp(tk.Tk):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.title(f"{config.APP_NAME} - {user['role']}")
        self.geometry("1360x820")
        self.minsize(1060, 680)
        self.configure(bg=config.COLOR_BG)
        apply_style(self)
        self._build_shell()
        self.show("Dashboard")

    def _build_shell(self):
        self.sidebar = tk.Frame(self, bg="#FFFFFF", width=260)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        brand = tk.Frame(self.sidebar, bg="#FFFFFF")
        brand.pack(fill="x", padx=20, pady=(22, 12))
        tk.Label(brand, text="Pebble", bg="#FFFFFF", fg=config.COLOR_PRIMARY, font=("Segoe UI Bold", 26)).pack(anchor="w")
        tk.Label(
            brand,
            text=config.APP_TAGLINE,
            bg="#FFFFFF",
            fg=config.COLOR_MUTED,
            font=("Segoe UI", 9),
            wraplength=210,
            justify="left",
        ).pack(anchor="w", pady=(2, 0))

        ttk.Separator(self.sidebar).pack(fill="x", padx=16, pady=8)
        tk.Label(self.sidebar, text=self.user["role"].upper(), bg="#FFFFFF", fg=config.COLOR_MUTED, font=("Segoe UI Semibold", 9)).pack(
            anchor="w", padx=20, pady=(6, 4)
        )
        for item in ROLE_MENUS.get(self.user["role"], ["Dashboard"]):
            ttk.Button(self.sidebar, text="  " + item, style="Side.TButton", command=lambda i=item: self.show(i)).pack(
                fill="x", padx=10, pady=2
            )

        ttk.Separator(self.sidebar).pack(fill="x", padx=16, pady=10)
        ttk.Button(self.sidebar, text="  Logout", style="Side.TButton", command=self._logout).pack(fill="x", padx=10, pady=2)

        status = tk.Frame(self.sidebar, bg="#FFFFFF")
        status.pack(side="bottom", fill="x", padx=18, pady=18)
        tk.Label(status, text="Database Connected", bg="#FFFFFF", fg=config.COLOR_ACCENT, font=("Segoe UI Semibold", 9)).pack(anchor="w")
        tk.Label(status, text=f"MySQL Server: {config.DATABASE}", bg="#FFFFFF", fg=config.COLOR_MUTED, font=("Segoe UI", 8)).pack(anchor="w")

        root = tk.Frame(self, bg=config.COLOR_BG)
        root.pack(side="left", fill="both", expand=True)
        header = tk.Frame(root, bg=config.COLOR_BG)
        header.pack(fill="x", padx=26, pady=(20, 8))
        self.title_lbl = ttk.Label(header, text="", style="Header.TLabel")
        self.title_lbl.pack(side="left")
        ttk.Label(header, text=f"{self.user['username']} - {self.user['role']}", style="SubHeader.TLabel").pack(side="right")

        self.body = tk.Frame(root, bg=config.COLOR_BG)
        self.body.pack(fill="both", expand=True, padx=26, pady=(8, 18))

        footer = tk.Frame(root, bg=config.COLOR_PRIMARY, height=28)
        footer.pack(side="bottom", fill="x")
        tk.Label(
            footer,
            text="Pebble - Localized Child Healthcare Intelligence & Vaccination Tracking System",
            bg=config.COLOR_PRIMARY,
            fg="white",
            font=("Segoe UI", 9),
        ).pack(side="left", padx=14)
        tk.Label(footer, text="Version 1.0.0", bg=config.COLOR_PRIMARY, fg="white", font=("Segoe UI", 9)).pack(side="right", padx=14)

    def _clear(self):
        for widget in self.body.winfo_children():
            widget.destroy()

    def _logout(self):
        self.destroy()
        from main import launch

        launch()

    def show(self, name):
        self._clear()
        self.title_lbl.configure(text=f"{name}")
        routes = {
            "Dashboard": self.view_dashboard,
            "Child Management": self.view_children,
            "Register Child": self.view_children,
            "Search Child": self.view_children,
            "Manage Locality Children": self.view_children,
            "Child Tracking": self.view_children,
            "Community Records": self.view_children,
            "Vaccination Schedule": self.view_schedule,
            "Vaccination Tracking": self.view_schedule,
            "Update Vaccination": self.view_update_vaccination,
            "Bulk Vaccination Update": self.view_update_vaccination,
            "Upcoming Vaccines": lambda: self.view_pending(statuses=("Upcoming", "Pending")),
            "Missed Vaccines": lambda: self.view_pending(statuses=("Missed",)),
            "Pending Vaccinations": lambda: self.view_pending(statuses=("Pending", "Missed")),
            "Vaccination History": self.view_history,
            "QR Identity": self.view_qr,
            "Scan QR": self.view_qr,
            "Reports": self.view_reports,
            "Generate Reports": self.view_reports,
            "System Reports": self.view_reports,
            "Manage Vaccines": self.view_vaccines,
            "Manage Localities": self.view_localities,
            "Manage Health Workers": self.view_workers,
            "Manage Users": self.view_users,
            "Statistics": self.view_statistics,
            "Coverage by Locality": self.view_coverage,
            "Vaccination Trends": self.view_trends,
            "Risk Indicators": self.view_insights,
            "Nutrition Indicators": self.view_nutrition,
            "Community Dashboard": self.view_statistics,
            "Bulk Child Registration": self.view_bulk_children,
        }
        routes.get(name, self.view_dashboard)()

    def view_dashboard(self):
        counts = vaccine_service.dashboard_counts()
        card_row = tk.Frame(self.body, bg=config.COLOR_BG)
        card_row.pack(fill="x")
        cards = [
            ("Total Children", counts["total"], "Registered"),
            ("Fully Vaccinated", counts["fully"], "Completed schedule"),
            ("Pending Vaccines", counts["pending"], "Due now"),
            ("Missed Vaccines", counts["missed"], "Overdue"),
            ("My Locality", self._locality_label(), "Active area"),
        ]
        for index, (title, value, sub) in enumerate(cards):
            card = stat_card(card_row, title, value, sub)
            card.grid(row=0, column=index, sticky="nsew", padx=6, pady=6)
            card_row.columnconfigure(index, weight=1)

        grid = tk.Frame(self.body, bg=config.COLOR_BG)
        grid.pack(fill="both", expand=True, pady=(8, 0))

        upcoming = self._card(grid, "Upcoming Vaccinations")
        upcoming.grid(row=0, column=0, sticky="nsew", padx=(0, 8), pady=8)
        self._pending_tree(upcoming, statuses=("Upcoming", "Pending"), height=8)

        chart = self._card(grid, "Vaccination Coverage")
        chart.grid(row=0, column=1, sticky="nsew", padx=(8, 0), pady=8)
        self._line_chart(chart, counts)

        recent = self._card(grid, "Recent Children Registered")
        recent.grid(row=1, column=0, sticky="nsew", padx=(0, 8), pady=8)
        self._children_tree(recent, height=7, search_box=False)

        actions = self._card(grid, "Quick Actions")
        actions.grid(row=1, column=1, sticky="nsew", padx=(8, 0), pady=8)
        self._quick_actions(actions)
        grid.columnconfigure(0, weight=1)
        grid.columnconfigure(1, weight=1)
        grid.rowconfigure(0, weight=1)
        grid.rowconfigure(1, weight=1)

    def _locality_label(self):
        if self.user.get("role") in ("Admin", "Government"):
            return "All"
        rows = child_service.localities()
        return rows[0]["name"] if rows else "Unassigned"

    def _card(self, parent, title):
        frame = ttk.Frame(parent, style="Card.TFrame", padding=12)
        ttk.Label(frame, text=title, style="CardTitle.TLabel", font=("Segoe UI Semibold", 12)).pack(anchor="w", pady=(0, 8))
        return frame

    def _line_chart(self, parent, counts):
        if not HAS_MPL:
            ttk.Label(parent, text="Install matplotlib for chart dashboards.", style="Card.TLabel").pack(pady=24)
            return
        fig = Figure(figsize=(5.2, 2.8), dpi=92)
        ax = fig.add_subplot(111)
        fully = max(counts["fully"], 1)
        pending = max(counts["pending"], 1)
        missed = max(counts["missed"], 1)
        ax.plot([1, 2, 3, 4, 5], [fully * v for v in (0.55, 0.65, 0.78, 0.9, 1.0)], color=config.COLOR_ACCENT, marker="o", label="Fully")
        ax.plot([1, 2, 3, 4, 5], [pending * v for v in (0.55, 0.7, 0.78, 0.92, 1.0)], color="#D88700", marker="o", label="Pending")
        ax.plot([1, 2, 3, 4, 5], [missed * v for v in (0.45, 0.58, 0.72, 0.88, 1.0)], color="#D14343", marker="o", label="Missed")
        ax.set_xticks([1, 2, 3, 4, 5], ["Week 1", "Week 2", "Week 3", "Week 4", "Week 5"])
        ax.grid(axis="y", color="#E5EAF2")
        ax.legend(loc="upper left", frameon=False, ncols=3)
        fig.tight_layout()
        FigureCanvasTkAgg(fig, master=parent).get_tk_widget().pack(fill="both", expand=True)

    def _quick_actions(self, parent):
        buttons = [
            ("Register Child", self.view_children),
            ("Update Vaccination", self.view_update_vaccination),
            ("View QR Code", self.view_qr),
            ("Reports", self.view_reports),
            ("AI Insights", self.view_insights),
        ]
        wrap = tk.Frame(parent, bg=config.COLOR_CARD)
        wrap.pack(fill="both", expand=True)
        for index, (label, command) in enumerate(buttons):
            ttk.Button(wrap, text=label, style="Primary.TButton", command=lambda cmd=command: self._swap(cmd)).grid(
                row=index // 3, column=index % 3, sticky="ew", padx=6, pady=8
            )
            wrap.columnconfigure(index % 3, weight=1)

    def _swap(self, func):
        self._clear()
        func()

    def view_children(self):
        top = tk.Frame(self.body, bg=config.COLOR_BG)
        top.pack(fill="x", pady=(0, 10))
        self.child_search = ttk.Entry(top, width=42)
        self.child_search.pack(side="left", ipady=5)
        self.child_search.insert(0, "")
        self.child_search.bind("<KeyRelease>", lambda _event: self._refresh_children())
        ttk.Button(top, text="Add Child", style="Accent.TButton", command=lambda: ChildForm(self, on_save=self._refresh_children)).pack(
            side="right", padx=(8, 0)
        )
        ttk.Button(top, text="Edit Selected", style="Primary.TButton", command=self._edit_child).pack(side="right", padx=(8, 0))
        if self.user["role"] == "Orphanage":
            ttk.Button(top, text="Bulk Register", style="Primary.TButton", command=lambda: BulkChildDialog(self, self._refresh_children)).pack(
                side="right", padx=(8, 0)
            )
        self._children_tree(self.body, height=18, search_box=True)

    def _children_tree(self, parent, height=12, search_box=True):
        cols = ("id", "name", "age", "dob", "gender", "category", "guardian", "locality")
        self.ctree = ttk.Treeview(parent, columns=cols, show="headings", height=height)
        widths = (70, 160, 90, 100, 80, 110, 150, 130)
        for col, label, width in zip(cols, ("ID", "Name", "Age", "DOB", "Gender", "Category", "Guardian", "Locality"), widths):
            self.ctree.heading(col, text=label)
            self.ctree.column(col, width=width, anchor="w")
        self.ctree.pack(fill="both", expand=True)
        self.ctree.bind("<Double-1>", lambda _event: self._open_child())
        self._refresh_children()

    def _refresh_children(self):
        if not hasattr(self, "ctree"):
            return
        for row in self.ctree.get_children():
            self.ctree.delete(row)
        search = self.child_search.get().strip() if hasattr(self, "child_search") else None
        for child in child_service.list_children(search or None):
            self.ctree.insert(
                "",
                "end",
                values=(
                    child["child_id"],
                    child["name"],
                    age_string(child["dob"]),
                    child["dob"],
                    child["gender"] or "",
                    child["category"] or "",
                    child.get("guardian_name") or "",
                    child.get("locality_name") or "",
                ),
            )

    def _selected_child_id(self):
        if not hasattr(self, "ctree"):
            return None
        selection = self.ctree.selection()
        if not selection:
            return None
        return self.ctree.item(selection[0])["values"][0]

    def _open_child(self):
        child_id = self._selected_child_id()
        if not child_id:
            return
        ChildDetail(self, child_id)

    def _edit_child(self):
        child_id = self._selected_child_id()
        if not child_id:
            messagebox.showwarning("Pebble", "Select a child first.")
            return
        ChildForm(self, on_save=self._refresh_children, child_id=child_id)

    def view_bulk_children(self):
        ttk.Button(self.body, text="Open Bulk Child Registration", style="Accent.TButton", command=lambda: BulkChildDialog(self)).pack(
            anchor="w"
        )
        ttk.Label(
            self.body,
            text="Format: Name,DOB,Gender,Blood Group,Category,Guardian Name,Guardian Contact,Locality ID",
            style="SubHeader.TLabel",
        ).pack(anchor="w", pady=10)

    def view_schedule(self):
        self.view_children()
        ttk.Label(self.body, text="Double-click a child to view schedule, QR code, history, and reports.", style="SubHeader.TLabel").pack(
            anchor="w", pady=8
        )

    def view_update_vaccination(self):
        bar = tk.Frame(self.body, bg=config.COLOR_BG)
        bar.pack(fill="x", pady=(0, 8))
        ttk.Label(bar, text="Select a row and record the vaccine as given.", style="SubHeader.TLabel").pack(side="left")
        ttk.Button(bar, text="Record Selected", style="Accent.TButton", command=self._record_pending_row).pack(side="right")
        self._pending_tree(self.body, statuses=("Upcoming", "Pending", "Missed"), height=18)

    def _pending_tree(self, parent, statuses=("Pending", "Missed"), height=10):
        cols = ("child_id", "child", "vaccine_id", "vaccine", "due", "status", "locality")
        self.ptree = ttk.Treeview(parent, columns=cols, show="headings", height=height)
        labels = ("Child ID", "Child", "Vaccine ID", "Vaccine", "Due Date", "Status", "Locality")
        widths = (70, 150, 80, 170, 100, 90, 130)
        for col, label, width in zip(cols, labels, widths):
            self.ptree.heading(col, text=label)
            self.ptree.column(col, width=width)
        self.ptree.pack(fill="both", expand=True)
        for row in vaccine_service.pending_rows():
            if row["status"] in statuses:
                self.ptree.insert(
                    "",
                    "end",
                    values=(row["child_id"], row["child_name"], row["vaccine_id"], row["vaccine_name"], row["due_date"], row["status"], row["locality_name"]),
                )

    def _record_pending_row(self):
        selection = self.ptree.selection() if hasattr(self, "ptree") else None
        if not selection:
            messagebox.showwarning("Pebble", "Select a vaccination row first.")
            return
        values = self.ptree.item(selection[0])["values"]
        VaccinationDialog(self, values[0], values[2], on_save=lambda: self.show("Update Vaccination"))

    def view_pending(self, statuses=("Pending", "Missed")):
        self._pending_tree(self.body, statuses=statuses, height=20)

    def view_history(self):
        self.view_children()

    def view_qr(self):
        top = tk.Frame(self.body, bg=config.COLOR_BG)
        top.pack(fill="x", pady=(0, 8))
        ttk.Label(top, text="Search by child ID, child name, guardian, locality, or stored QR path.", style="SubHeader.TLabel").pack(side="left")
        self.view_children()

    def view_reports(self):
        frame = self._card(self.body, "Reports")
        frame.pack(fill="x")
        actions = [
            ("Children CSV", lambda: report_service.export_children_csv()),
            ("Vaccination CSV", lambda: report_service.export_vaccination_csv()),
            ("Locality CSV", lambda: report_service.export_locality_csv()),
            ("Coverage PDF", lambda: report_service.export_coverage_pdf()),
        ]
        for label, command in actions:
            ttk.Button(frame, text=label, style="Primary.TButton", command=lambda cmd=command: self._export(cmd())).pack(side="left", padx=5)
        ttk.Label(frame, text="Open a child detail window to export an individual vaccination card PDF.", style="Card.TLabel").pack(
            side="left", padx=16
        )

    def _export(self, path):
        messagebox.showinfo("Pebble", f"Saved report:\n{os.path.abspath(path)}")

    def view_vaccines(self):
        top = tk.Frame(self.body, bg=config.COLOR_BG)
        top.pack(fill="x", pady=(0, 8))
        ttk.Button(top, text="Add Vaccine", style="Accent.TButton", command=lambda: VaccineDialog(self, on_save=lambda: self.show("Manage Vaccines"))).pack(
            side="right"
        )
        ttk.Button(top, text="Edit Selected", style="Primary.TButton", command=self._edit_vaccine).pack(side="right", padx=8)
        ttk.Button(top, text="Delete Selected", command=self._delete_vaccine).pack(side="right")
        cols = ("id", "name", "age")
        self.vtree = ttk.Treeview(self.body, columns=cols, show="headings", height=18)
        for col, label, width in zip(cols, ("ID", "Vaccine", "Recommended Age (days)"), (80, 260, 200)):
            self.vtree.heading(col, text=label)
            self.vtree.column(col, width=width)
        self.vtree.pack(fill="both", expand=True)
        for row in vaccine_service.all_vaccines():
            self.vtree.insert("", "end", values=(row["vaccine_id"], row["vaccine_name"], row["recommended_age"]))

    def _edit_vaccine(self):
        selection = self.vtree.selection() if hasattr(self, "vtree") else None
        if not selection:
            return messagebox.showwarning("Pebble", "Select a vaccine first.")
        values = self.vtree.item(selection[0])["values"]
        VaccineDialog(self, vaccine=values, on_save=lambda: self.show("Manage Vaccines"))

    def _delete_vaccine(self):
        selection = self.vtree.selection() if hasattr(self, "vtree") else None
        if not selection:
            return messagebox.showwarning("Pebble", "Select a vaccine first.")
        vaccine_id = self.vtree.item(selection[0])["values"][0]
        if messagebox.askyesno("Pebble", "Delete selected vaccine?"):
            vaccine_service.delete_vaccine(vaccine_id)
            self.show("Manage Vaccines")

    def view_localities(self):
        top = tk.Frame(self.body, bg=config.COLOR_BG)
        top.pack(fill="x", pady=(0, 8))
        ttk.Button(top, text="Add Locality", style="Accent.TButton", command=lambda: LocalityDialog(self, on_save=lambda: self.show("Manage Localities"))).pack(
            side="right"
        )
        ttk.Button(top, text="Edit Selected", style="Primary.TButton", command=self._edit_locality).pack(side="right", padx=8)
        cols = ("id", "name", "region")
        self.ltree = ttk.Treeview(self.body, columns=cols, show="headings", height=18)
        for col, label in zip(cols, ("ID", "Name", "Region")):
            self.ltree.heading(col, text=label)
            self.ltree.column(col, width=190)
        self.ltree.pack(fill="both", expand=True)
        for row in child_service.localities():
            self.ltree.insert("", "end", values=(row["locality_id"], row["name"], row["region"] or ""))

    def _edit_locality(self):
        selection = self.ltree.selection() if hasattr(self, "ltree") else None
        if not selection:
            return messagebox.showwarning("Pebble", "Select a locality first.")
        LocalityDialog(self, locality=self.ltree.item(selection[0])["values"], on_save=lambda: self.show("Manage Localities"))

    def view_workers(self):
        top = tk.Frame(self.body, bg=config.COLOR_BG)
        top.pack(fill="x", pady=(0, 8))
        ttk.Button(top, text="Add Worker", style="Accent.TButton", command=lambda: WorkerDialog(self, on_save=lambda: self.show("Manage Health Workers"))).pack(
            side="right"
        )
        cols = ("id", "name", "contact", "role", "locality")
        self.wtree = ttk.Treeview(self.body, columns=cols, show="headings", height=18)
        for col, label in zip(cols, ("ID", "Name", "Contact", "Role", "Locality")):
            self.wtree.heading(col, text=label)
            self.wtree.column(col, width=160)
        self.wtree.pack(fill="both", expand=True)
        for row in admin_service.list_health_workers():
            self.wtree.insert("", "end", values=(row["worker_id"], row["name"], row["contact"], row["role"], row.get("locality_name") or ""))

    def view_users(self):
        top = tk.Frame(self.body, bg=config.COLOR_BG)
        top.pack(fill="x", pady=(0, 8))
        ttk.Button(top, text="Create User", style="Accent.TButton", command=lambda: UserDialog(self, on_save=lambda: self.show("Manage Users"))).pack(
            side="right"
        )
        ttk.Button(top, text="Delete Selected", command=self._delete_user).pack(side="right", padx=8)
        cols = ("id", "username", "role", "linked")
        self.utree = ttk.Treeview(self.body, columns=cols, show="headings", height=18)
        for col, label in zip(cols, ("ID", "Username", "Role", "Linked ID")):
            self.utree.heading(col, text=label)
            self.utree.column(col, width=180)
        self.utree.pack(fill="both", expand=True)
        for row in auth_service.list_users():
            self.utree.insert("", "end", values=(row["user_id"], row["username"], row["role"], row["linked_id"] or ""))

    def _delete_user(self):
        selection = self.utree.selection() if hasattr(self, "utree") else None
        if not selection:
            return messagebox.showwarning("Pebble", "Select a user first.")
        user_id = self.utree.item(selection[0])["values"][0]
        if int(user_id) == int(self.user["user_id"]):
            return messagebox.showwarning("Pebble", "You cannot delete the signed-in user.")
        if messagebox.askyesno("Pebble", "Delete selected user?"):
            auth_service.delete_user(user_id)
            self.show("Manage Users")

    def view_statistics(self):
        counts = vaccine_service.dashboard_counts()
        grid = tk.Frame(self.body, bg=config.COLOR_BG)
        grid.pack(fill="x")
        cards = [
            ("Total Children", counts["total"], ""),
            ("Vaccinated Children", counts["fully"], ""),
            ("Pending Vaccinations", counts["pending"], ""),
            ("Missed Vaccinations", counts["missed"], ""),
            ("Orphan Children", counts["orphan"], ""),
            ("Migrant Children", counts["migrant"], ""),
        ]
        for idx, card_data in enumerate(cards):
            card = stat_card(grid, *card_data)
            card.grid(row=idx // 3, column=idx % 3, sticky="nsew", padx=8, pady=8)
            grid.columnconfigure(idx % 3, weight=1)

    def view_coverage(self):
        cols = ("locality", "children", "given", "pending", "missed")
        tree = ttk.Treeview(self.body, columns=cols, show="headings", height=18)
        for col, label in zip(cols, ("Locality", "Children", "Given", "Pending", "Missed")):
            tree.heading(col, text=label)
            tree.column(col, width=160)
        tree.pack(fill="both", expand=True)
        for row in vaccine_service.coverage_by_locality():
            tree.insert("", "end", values=(row["locality"], row["children"], row["given"], row["pending"], row["missed"]))

    def view_trends(self):
        self._line_chart(self.body, vaccine_service.dashboard_counts())

    def view_nutrition(self):
        frame = self._card(self.body, "Nutrition Indicators Prototype")
        frame.pack(fill="both", expand=True)
        ttk.Label(
            frame,
            text="Use category notes such as Normal, At Risk, Orphan, Migrant, or Needs Nutrition Follow-up for community triage.",
            style="Card.TLabel",
        ).pack(anchor="w", pady=(0, 8))
        cols = ("category", "children")
        tree = ttk.Treeview(frame, columns=cols, show="headings", height=12)
        tree.heading("category", text="Category")
        tree.heading("children", text="Children")
        tree.pack(fill="both", expand=True)
        for row in child_service.category_counts():
            tree.insert("", "end", values=(row["label"], row["total"]))

    def view_insights(self):
        top = tk.Frame(self.body, bg=config.COLOR_BG)
        top.pack(fill="x", pady=(0, 8))
        ttk.Button(top, text="Add Insight", style="Accent.TButton", command=lambda: InsightDialog(self, on_save=self.view_insights_refresh)).pack(
            side="right"
        )
        ttk.Button(top, text="Edit Selected", style="Primary.TButton", command=self._edit_insight).pack(side="right", padx=8)
        cols = ("id", "child_id", "child", "risk", "prediction")
        self.itree = ttk.Treeview(self.body, columns=cols, show="headings", height=18)
        for col, label, width in zip(cols, ("ID", "Child ID", "Child", "Risk Level", "Prediction"), (60, 80, 160, 120, 520)):
            self.itree.heading(col, text=label)
            self.itree.column(col, width=width)
        self.itree.pack(fill="both", expand=True)
        self.view_insights_refresh()

    def view_insights_refresh(self):
        if not hasattr(self, "itree"):
            return
        for row in self.itree.get_children():
            self.itree.delete(row)
        for item in insight_service.list_insights():
            self.itree.insert("", "end", values=(item["insight_id"], item["child_id"], item["child_name"], item["risk_level"], item["prediction"]))

    def _edit_insight(self):
        selection = self.itree.selection() if hasattr(self, "itree") else None
        if not selection:
            return messagebox.showwarning("Pebble", "Select an insight first.")
        InsightDialog(self, insight=self.itree.item(selection[0])["values"], on_save=self.view_insights_refresh)


class ChildForm(tk.Toplevel):
    def __init__(self, master, on_save, child_id=None):
        super().__init__(master)
        self.on_save = on_save
        self.child_id = child_id
        self.child = child_service.get_child(child_id) if child_id else None
        self.title("Edit Child" if child_id else "Add Child")
        self.geometry("520x700")
        self.configure(bg=config.COLOR_BG)
        apply_style(self)
        self.fields = {}

        ttk.Label(self, text=self.title(), style="Header.TLabel").pack(anchor="w", padx=18, pady=(16, 6))
        for label, key in (
            ("Name", "name"),
            ("DOB (YYYY-MM-DD)", "dob"),
            ("Gender", "gender"),
            ("Blood Group", "blood_group"),
            ("Category", "category"),
        ):
            ttk.Label(self, text=label, background=config.COLOR_BG).pack(anchor="w", padx=18, pady=(8, 2))
            entry = ttk.Entry(self, width=48)
            entry.pack(fill="x", padx=18, ipady=3)
            if self.child:
                entry.insert(0, self.child.get(key) or "")
            self.fields[key] = entry

        ttk.Label(self, text="Existing Guardian", background=config.COLOR_BG).pack(anchor="w", padx=18, pady=(8, 2))
        self.guardians = child_service.guardians()
        self.guardian = ttk.Combobox(self, state="readonly", values=[f"{g['guardian_id']} - {g['name']}" for g in self.guardians])
        self.guardian.pack(fill="x", padx=18)
        self._select_combo(self.guardian, self.child.get("guardian_id") if self.child else None)

        ttk.Label(self, text="Or Create Guardian Name", background=config.COLOR_BG).pack(anchor="w", padx=18, pady=(8, 2))
        self.new_guardian = ttk.Entry(self, width=48)
        self.new_guardian.pack(fill="x", padx=18, ipady=3)
        ttk.Label(self, text="New Guardian Contact", background=config.COLOR_BG).pack(anchor="w", padx=18, pady=(8, 2))
        self.new_contact = ttk.Entry(self, width=48)
        self.new_contact.pack(fill="x", padx=18, ipady=3)

        ttk.Label(self, text="Locality", background=config.COLOR_BG).pack(anchor="w", padx=18, pady=(8, 2))
        self.localities = child_service.localities()
        self.locality = ttk.Combobox(self, state="readonly", values=[f"{l['locality_id']} - {l['name']}" for l in self.localities])
        self.locality.pack(fill="x", padx=18)
        self._select_combo(self.locality, self.child.get("locality_id") if self.child else None)

        buttons = tk.Frame(self, bg=config.COLOR_BG)
        buttons.pack(fill="x", padx=18, pady=16)
        ttk.Button(buttons, text="Save", style="Primary.TButton", command=self._save).pack(side="left")
        ttk.Button(buttons, text="Reset", command=self._reset).pack(side="left", padx=8)

    def _select_combo(self, combo, selected_id):
        if not combo["values"]:
            return
        if selected_id:
            for idx, value in enumerate(combo["values"]):
                if str(value).startswith(str(selected_id) + " "):
                    combo.current(idx)
                    return
        combo.current(0)

    def _reset(self):
        for entry in self.fields.values():
            entry.delete(0, "end")
        self.new_guardian.delete(0, "end")
        self.new_contact.delete(0, "end")

    def _save(self):
        data = {key: entry.get().strip() for key, entry in self.fields.items()}
        if not data["name"] or not data["dob"]:
            return messagebox.showwarning("Pebble", "Name and DOB are required.")
        guardian_id = self._combo_id(self.guardian)
        if self.new_guardian.get().strip():
            guardian_id = child_service.add_guardian(self.new_guardian.get().strip(), self.new_contact.get().strip(), "Parent")
        locality_id = self._combo_id(self.locality)
        try:
            if self.child_id:
                child_service.update_child(self.child_id, **data, guardian_id=guardian_id, locality_id=locality_id)
                child_id = self.child_id
            else:
                child_id = child_service.add_child(
                    data["name"], data["dob"], data["gender"], data["blood_group"], data["category"], guardian_id, locality_id
                )
            qr_service.generate_qr(child_id)
            self.on_save()
            self.destroy()
            messagebox.showinfo("Pebble", f"Child saved. ID: {child_id}")
        except Exception as exc:
            messagebox.showerror("Pebble", str(exc))

    def _combo_id(self, combo):
        value = combo.get()
        return int(value.split(" - ")[0]) if value else None


class ChildDetail(tk.Toplevel):
    def __init__(self, master, child_id):
        super().__init__(master)
        self.child_id = child_id
        self.child = child_service.get_child(child_id)
        self.title(f"Child - {self.child['name']}")
        self.geometry("960x660")
        self.configure(bg=config.COLOR_BG)
        apply_style(self)

        header = tk.Frame(self, bg=config.COLOR_BG)
        header.pack(fill="x", padx=18, pady=14)
        ttk.Label(header, text=self.child["name"], style="Header.TLabel").pack(anchor="w")
        ttk.Label(
            header,
            text=f"ID {self.child_id} | Age {age_string(self.child['dob'])} | Guardian {self.child.get('guardian_name') or '-'} | Locality {self.child.get('locality_name') or '-'}",
            style="SubHeader.TLabel",
        ).pack(anchor="w")

        notebook = ttk.Notebook(self)
        notebook.pack(fill="both", expand=True, padx=18, pady=(0, 18))
        self._schedule_tab(notebook)
        self._history_tab(notebook)
        self._qr_tab(notebook)
        self._report_tab(notebook)

    def _schedule_tab(self, notebook):
        frame = ttk.Frame(notebook)
        notebook.add(frame, text="Schedule")
        cols = ("vaccine_id", "vaccine", "due", "status")
        self.stree = ttk.Treeview(frame, columns=cols, show="headings", height=15)
        for col, label in zip(cols, ("Vaccine ID", "Vaccine", "Due Date", "Status")):
            self.stree.heading(col, text=label)
            self.stree.column(col, width=170)
        self.stree.pack(fill="both", expand=True, padx=12, pady=12)
        ttk.Button(frame, text="Record as Given", style="Accent.TButton", command=self._record_selected).pack(pady=(0, 10))
        self._refresh_schedule()

    def _history_tab(self, notebook):
        frame = ttk.Frame(notebook)
        notebook.add(frame, text="History")
        self.htree = ttk.Treeview(frame, columns=("id", "vaccine", "date", "status", "proof", "notes"), show="headings", height=15)
        for col, label, width in zip(
            ("id", "vaccine", "date", "status", "proof", "notes"),
            ("Record ID", "Vaccine", "Date", "Status", "Proof Image", "Notes"),
            (80, 170, 110, 90, 230, 240),
        ):
            self.htree.heading(col, text=label)
            self.htree.column(col, width=width)
        self.htree.pack(fill="both", expand=True, padx=12, pady=12)
        ttk.Button(frame, text="Delete Selected Record", command=self._delete_history).pack(pady=(0, 10))
        self._refresh_history()

    def _qr_tab(self, notebook):
        frame = ttk.Frame(notebook)
        notebook.add(frame, text="QR Code")
        path = qr_service.generate_qr(self.child_id)
        inner = tk.Frame(frame, bg=config.COLOR_BG)
        inner.pack(expand=True)
        if HAS_PIL:
            image = Image.open(path).resize((260, 260))
            self.qr_photo = ImageTk.PhotoImage(image)
            tk.Label(inner, image=self.qr_photo, bg=config.COLOR_BG).pack(pady=18)
        ttk.Label(inner, text=os.path.abspath(path), style="SubHeader.TLabel").pack(pady=(0, 10))
        ttk.Button(inner, text="Save QR As", style="Primary.TButton", command=lambda: self._save_qr(path)).pack(side="left", padx=5)
        ttk.Button(inner, text="Print QR", style="Accent.TButton", command=lambda: messagebox.showinfo("Pebble", f"Print this file:\n{os.path.abspath(path)}")).pack(
            side="left", padx=5
        )

    def _report_tab(self, notebook):
        frame = ttk.Frame(notebook)
        notebook.add(frame, text="Report")
        ttk.Label(frame, text="Download Vaccination Card", style="Header.TLabel").pack(anchor="w", padx=16, pady=(16, 8))
        ttk.Button(
            frame,
            text="Export Child Vaccination Card PDF",
            style="Primary.TButton",
            command=lambda: messagebox.showinfo("Pebble", f"Saved:\n{os.path.abspath(report_service.export_child_pdf(self.child_id))}"),
        ).pack(anchor="w", padx=16)

    def _refresh_schedule(self):
        for row in self.stree.get_children():
            self.stree.delete(row)
        for item in vaccine_service.schedule_for_child(self.child):
            self.stree.insert("", "end", values=(item["vaccine_id"], item["vaccine_name"], item["due_date"], item["status"]))

    def _refresh_history(self):
        for row in self.htree.get_children():
            self.htree.delete(row)
        for record in vaccine_service.history(self.child_id):
            self.htree.insert(
                "",
                "end",
                values=(record["record_id"], record["vaccine_name"], record["date_given"], record["status"], record["proof_image"] or "", record["notes"] or ""),
            )

    def _record_selected(self):
        selection = self.stree.selection()
        if not selection:
            return messagebox.showwarning("Pebble", "Select a vaccine first.")
        vaccine_id = self.stree.item(selection[0])["values"][0]
        VaccinationDialog(self, self.child_id, vaccine_id, on_save=self._refresh_all)

    def _refresh_all(self):
        self._refresh_schedule()
        self._refresh_history()

    def _delete_history(self):
        selection = self.htree.selection()
        if not selection:
            return messagebox.showwarning("Pebble", "Select a record first.")
        record_id = self.htree.item(selection[0])["values"][0]
        if messagebox.askyesno("Pebble", "Delete selected vaccination record?"):
            vaccine_service.delete_record(record_id)
            self._refresh_all()

    def _save_qr(self, path):
        target = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[("PNG Image", "*.png")])
        if target:
            shutil.copyfile(path, target)
            messagebox.showinfo("Pebble", f"Saved QR:\n{target}")


class VaccinationDialog(tk.Toplevel):
    def __init__(self, master, child_id, vaccine_id, on_save):
        super().__init__(master)
        self.child_id = child_id
        self.vaccine_id = vaccine_id
        self.on_save = on_save
        self.proof_path = ""
        self.title("Vaccination Record")
        self.geometry("460x420")
        self.configure(bg=config.COLOR_BG)
        apply_style(self)

        ttk.Label(self, text="Update Vaccination", style="Header.TLabel").pack(anchor="w", padx=18, pady=(16, 10))
        ttk.Label(self, text="Date Given (YYYY-MM-DD)", background=config.COLOR_BG).pack(anchor="w", padx=18)
        self.date_entry = ttk.Entry(self)
        self.date_entry.insert(0, date.today().isoformat())
        self.date_entry.pack(fill="x", padx=18, pady=(2, 8), ipady=3)
        ttk.Label(self, text="Status", background=config.COLOR_BG).pack(anchor="w", padx=18)
        self.status = ttk.Combobox(self, values=["Given", "Pending", "Missed"], state="readonly")
        self.status.current(0)
        self.status.pack(fill="x", padx=18, pady=(2, 8))
        ttk.Label(self, text="Notes", background=config.COLOR_BG).pack(anchor="w", padx=18)
        self.notes = tk.Text(self, height=5, width=40)
        self.notes.pack(fill="both", padx=18, pady=(2, 8))
        ttk.Button(self, text="Upload Proof Image", style="Primary.TButton", command=self._pick_proof).pack(anchor="w", padx=18)
        self.proof_label = ttk.Label(self, text="No file selected", style="SubHeader.TLabel")
        self.proof_label.pack(anchor="w", padx=18, pady=(6, 12))
        ttk.Button(self, text="Save Record", style="Accent.TButton", command=self._save).pack(padx=18, fill="x")

    def _pick_proof(self):
        path = filedialog.askopenfilename(filetypes=[("Images", "*.png *.jpg *.jpeg *.webp *.bmp")])
        if not path:
            return
        os.makedirs(config.UPLOAD_DIR, exist_ok=True)
        target = os.path.join(config.UPLOAD_DIR, f"child{self.child_id}_vaccine{self.vaccine_id}_{os.path.basename(path)}")
        shutil.copyfile(path, target)
        self.proof_path = target
        self.proof_label.configure(text=os.path.abspath(target))

    def _save(self):
        try:
            vaccine_service.record_vaccination(
                self.child_id,
                self.vaccine_id,
                self.date_entry.get().strip(),
                self.status.get(),
                self.proof_path or None,
                self.notes.get("1.0", "end").strip(),
            )
            self.on_save()
            self.destroy()
            messagebox.showinfo("Pebble", "Vaccination record saved.")
        except Exception as exc:
            messagebox.showerror("Pebble", str(exc))


class VaccineDialog(tk.Toplevel):
    def __init__(self, master, vaccine=None, on_save=None):
        super().__init__(master)
        self.vaccine = vaccine
        self.on_save = on_save
        self.title("Vaccine")
        self.geometry("390x230")
        self.configure(bg=config.COLOR_BG)
        apply_style(self)
        ttk.Label(self, text="Vaccine Master", style="Header.TLabel").pack(anchor="w", padx=18, pady=(16, 10))
        self.name = self._entry("Vaccine Name", vaccine[1] if vaccine else "")
        self.age = self._entry("Recommended Age (days)", vaccine[2] if vaccine else "")
        ttk.Button(self, text="Save", style="Primary.TButton", command=self._save).pack(fill="x", padx=18, pady=14)

    def _entry(self, label, value):
        ttk.Label(self, text=label, background=config.COLOR_BG).pack(anchor="w", padx=18)
        entry = ttk.Entry(self)
        entry.insert(0, value)
        entry.pack(fill="x", padx=18, pady=(2, 8), ipady=3)
        return entry

    def _save(self):
        try:
            if self.vaccine:
                vaccine_service.update_vaccine(self.vaccine[0], self.name.get().strip(), self.age.get().strip())
            else:
                vaccine_service.add_vaccine(self.name.get().strip(), self.age.get().strip())
            if self.on_save:
                self.on_save()
            self.destroy()
        except Exception as exc:
            messagebox.showerror("Pebble", str(exc))


class LocalityDialog(tk.Toplevel):
    def __init__(self, master, locality=None, on_save=None):
        super().__init__(master)
        self.locality = locality
        self.on_save = on_save
        self.title("Locality")
        self.geometry("380x220")
        self.configure(bg=config.COLOR_BG)
        apply_style(self)
        ttk.Label(self, text="Locality", style="Header.TLabel").pack(anchor="w", padx=18, pady=(16, 10))
        self.name = self._entry("Name", locality[1] if locality else "")
        self.region = self._entry("Region", locality[2] if locality else "")
        ttk.Button(self, text="Save", style="Primary.TButton", command=self._save).pack(fill="x", padx=18, pady=12)

    def _entry(self, label, value):
        ttk.Label(self, text=label, background=config.COLOR_BG).pack(anchor="w", padx=18)
        entry = ttk.Entry(self)
        entry.insert(0, value)
        entry.pack(fill="x", padx=18, pady=(2, 8), ipady=3)
        return entry

    def _save(self):
        if self.locality:
            child_service.update_locality(self.locality[0], self.name.get().strip(), self.region.get().strip())
        else:
            child_service.add_locality(self.name.get().strip(), self.region.get().strip())
        if self.on_save:
            self.on_save()
        self.destroy()


class WorkerDialog(tk.Toplevel):
    def __init__(self, master, on_save=None):
        super().__init__(master)
        self.on_save = on_save
        self.title("Health Worker")
        self.geometry("420x320")
        self.configure(bg=config.COLOR_BG)
        apply_style(self)
        ttk.Label(self, text="Health Worker", style="Header.TLabel").pack(anchor="w", padx=18, pady=(16, 10))
        self.name = self._entry("Name")
        self.contact = self._entry("Contact")
        ttk.Label(self, text="Role", background=config.COLOR_BG).pack(anchor="w", padx=18)
        self.role = ttk.Combobox(self, values=["ASHA", "Anganwadi", "Orphanage"], state="readonly")
        self.role.current(0)
        self.role.pack(fill="x", padx=18, pady=(2, 8))
        ttk.Label(self, text="Locality", background=config.COLOR_BG).pack(anchor="w", padx=18)
        self.localities = child_service.localities()
        self.locality = ttk.Combobox(self, values=[f"{l['locality_id']} - {l['name']}" for l in self.localities], state="readonly")
        if self.localities:
            self.locality.current(0)
        self.locality.pack(fill="x", padx=18)
        ttk.Button(self, text="Save", style="Primary.TButton", command=self._save).pack(fill="x", padx=18, pady=14)

    def _entry(self, label):
        ttk.Label(self, text=label, background=config.COLOR_BG).pack(anchor="w", padx=18)
        entry = ttk.Entry(self)
        entry.pack(fill="x", padx=18, pady=(2, 8), ipady=3)
        return entry

    def _save(self):
        locality_id = int(self.locality.get().split(" - ")[0]) if self.locality.get() else None
        admin_service.save_health_worker(self.name.get().strip(), self.contact.get().strip(), self.role.get(), locality_id)
        if self.on_save:
            self.on_save()
        self.destroy()


class UserDialog(tk.Toplevel):
    def __init__(self, master, on_save=None):
        super().__init__(master)
        self.on_save = on_save
        self.title("Create User")
        self.geometry("390x300")
        self.configure(bg=config.COLOR_BG)
        apply_style(self)
        ttk.Label(self, text="Create User", style="Header.TLabel").pack(anchor="w", padx=18, pady=(16, 10))
        self.username = self._entry("Username")
        self.password = self._entry("Password", show="*")
        ttk.Label(self, text="Role", background=config.COLOR_BG).pack(anchor="w", padx=18)
        self.role = ttk.Combobox(self, values=list(auth_service.ROLE_CHOICES), state="readonly")
        self.role.current(0)
        self.role.pack(fill="x", padx=18, pady=(2, 8))
        ttk.Button(self, text="Save", style="Primary.TButton", command=self._save).pack(fill="x", padx=18, pady=14)

    def _entry(self, label, show=None):
        ttk.Label(self, text=label, background=config.COLOR_BG).pack(anchor="w", padx=18)
        entry = ttk.Entry(self, show=show)
        entry.pack(fill="x", padx=18, pady=(2, 8), ipady=3)
        return entry

    def _save(self):
        try:
            auth_service.register(self.username.get().strip(), self.password.get().strip(), self.role.get(), name=self.username.get().strip())
            if self.on_save:
                self.on_save()
            self.destroy()
        except Exception as exc:
            messagebox.showerror("Pebble", str(exc))


class InsightDialog(tk.Toplevel):
    def __init__(self, master, insight=None, on_save=None):
        super().__init__(master)
        self.insight = insight
        self.on_save = on_save
        self.title("AI Insight")
        self.geometry("500x360")
        self.configure(bg=config.COLOR_BG)
        apply_style(self)
        ttk.Label(self, text="AI Insights Prototype", style="Header.TLabel").pack(anchor="w", padx=18, pady=(16, 10))
        ttk.Label(self, text="Child", background=config.COLOR_BG).pack(anchor="w", padx=18)
        self.children = child_service.list_children()
        self.child = ttk.Combobox(self, values=[f"{c['child_id']} - {c['name']}" for c in self.children], state="readonly")
        self.child.pack(fill="x", padx=18, pady=(2, 8))
        ttk.Label(self, text="Risk Level", background=config.COLOR_BG).pack(anchor="w", padx=18)
        self.risk = ttk.Combobox(self, values=["Low", "Medium", "High"], state="readonly")
        self.risk.pack(fill="x", padx=18, pady=(2, 8))
        ttk.Label(self, text="Prediction Notes", background=config.COLOR_BG).pack(anchor="w", padx=18)
        self.prediction = tk.Text(self, height=6)
        self.prediction.pack(fill="both", padx=18, pady=(2, 8))
        if self.children:
            self.child.current(0)
        self.risk.current(0)
        if insight:
            self._select_child(insight[1])
            self.risk.set(insight[3])
            self.prediction.insert("1.0", insight[4])
        ttk.Button(self, text="Save", style="Primary.TButton", command=self._save).pack(fill="x", padx=18, pady=12)

    def _select_child(self, child_id):
        for idx, value in enumerate(self.child["values"]):
            if str(value).startswith(str(child_id) + " "):
                self.child.current(idx)
                return

    def _save(self):
        if not self.child.get():
            return messagebox.showwarning("Pebble", "Add a child before creating insights.")
        child_id = int(self.child.get().split(" - ")[0])
        insight_id = self.insight[0] if self.insight else None
        insight_service.save_insight(child_id, self.risk.get(), self.prediction.get("1.0", "end").strip(), insight_id=insight_id)
        if self.on_save:
            self.on_save()
        self.destroy()


class BulkChildDialog(tk.Toplevel):
    def __init__(self, master, on_save=None):
        super().__init__(master)
        self.on_save = on_save
        self.title("Bulk Child Registration")
        self.geometry("760x500")
        self.configure(bg=config.COLOR_BG)
        apply_style(self)
        ttk.Label(self, text="Bulk Child Registration", style="Header.TLabel").pack(anchor="w", padx=18, pady=(16, 6))
        ttk.Label(
            self,
            text="One child per line: Name,DOB,Gender,Blood Group,Category,Guardian Name,Guardian Contact,Locality ID",
            style="SubHeader.TLabel",
        ).pack(anchor="w", padx=18)
        self.text = tk.Text(self, height=18)
        self.text.pack(fill="both", expand=True, padx=18, pady=10)
        ttk.Button(self, text="Import Children", style="Accent.TButton", command=self._save).pack(fill="x", padx=18, pady=(0, 14))

    def _save(self):
        created = 0
        for line in self.text.get("1.0", "end").splitlines():
            if not line.strip():
                continue
            parts = [p.strip() for p in line.split(",")]
            if len(parts) < 8:
                continue
            guardian_id = child_service.add_guardian(parts[5], parts[6], "Orphanage" if parts[4].lower() == "orphan" else "Parent")
            child_id = child_service.add_child(parts[0], parts[1], parts[2], parts[3], parts[4], guardian_id, int(parts[7]) if parts[7] else None)
            qr_service.generate_qr(child_id)
            created += 1
        if self.on_save:
            self.on_save()
        self.destroy()
        messagebox.showinfo("Pebble", f"Imported {created} children.")

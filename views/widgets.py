"""Shared styled Tk widgets."""
import tkinter as tk
from tkinter import ttk
import config

def apply_style(root):
    style = ttk.Style(root)
    try: style.theme_use("clam")
    except: pass
    style.configure(".", font=("Segoe UI", 10), background=config.COLOR_BG, foreground=config.COLOR_TEXT)
    style.configure("TFrame", background=config.COLOR_BG)
    style.configure("Card.TFrame", background=config.COLOR_CARD, relief="flat")
    style.configure("Sidebar.TFrame", background="#FFFFFF")
    style.configure("Header.TLabel", background=config.COLOR_BG, font=("Segoe UI Semibold", 18), foreground=config.COLOR_PRIMARY)
    style.configure("SubHeader.TLabel", background=config.COLOR_BG, font=("Segoe UI", 11), foreground=config.COLOR_MUTED)
    style.configure("Card.TLabel", background=config.COLOR_CARD, foreground=config.COLOR_TEXT)
    style.configure("CardTitle.TLabel", background=config.COLOR_CARD, font=("Segoe UI Semibold", 11), foreground=config.COLOR_MUTED)
    style.configure("CardValue.TLabel", background=config.COLOR_CARD, font=("Segoe UI Bold", 22), foreground=config.COLOR_PRIMARY)
    style.configure("Primary.TButton", background=config.COLOR_PRIMARY, foreground="white", padding=8, borderwidth=0)
    style.map("Primary.TButton", background=[("active","#174a99")])
    style.configure("Accent.TButton", background=config.COLOR_ACCENT, foreground="white", padding=8, borderwidth=0)
    style.map("Accent.TButton", background=[("active","#178755")])
    style.configure("Side.TButton", background="#FFFFFF", foreground=config.COLOR_TEXT, padding=10, borderwidth=0, anchor="w")
    style.map("Side.TButton", background=[("active","#E8F0FB")])
    style.configure("Treeview", background="white", fieldbackground="white", rowheight=26, font=("Segoe UI",10))
    style.configure("Treeview.Heading", background="#E8F0FB", foreground=config.COLOR_PRIMARY, font=("Segoe UI Semibold",10))

def stat_card(parent, title, value, sub=""):
    f = ttk.Frame(parent, style="Card.TFrame", padding=14)
    ttk.Label(f, text=title, style="CardTitle.TLabel").pack(anchor="w")
    ttk.Label(f, text=str(value), style="CardValue.TLabel").pack(anchor="w", pady=(4,0))
    if sub: ttk.Label(f, text=sub, style="Card.TLabel", foreground=config.COLOR_MUTED).pack(anchor="w")
    return f

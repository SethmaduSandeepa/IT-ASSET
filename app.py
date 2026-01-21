#!/usr/bin/env python3
"""
IT Asset Management App (Tkinter + SQLite)

Features:
- Add / edit / delete assets
- Save hardware and troubleshooting details
- Generate barcode (Code128) PNG files
- Scan barcode with webcam (pyzbar + OpenCV) or use keyboard-wedge barcode scanner
- Export assets to Excel (.xlsx) via pandas

Run:
    python app.py
"""
import os
import sqlite3
import threading
from datetime import datetime
from tkinter import (
    Tk, StringVar, Text, END, Frame, Label, Entry, Button, BOTH, X, Y, LEFT, RIGHT, filedialog, messagebox, Canvas
)
from tkinter import ttk
from PIL import Image, ImageTk
import pandas as pd

# Barcode printing to thermal printer
try:
    import os as os_module
    import sys
    # Try to handle escpos data file issues
    try:
        from escpos.printer import Usb
        PRINTER_AVAILABLE = True
    except (ImportError, FileNotFoundError, OSError):
        # escpos might fail due to missing capabilities.json
        # Try creating a minimal capabilities file if needed
        try:
            import json
            escpos_dir = os_module.path.join(os_module.path.dirname(sys.executable), '..', 'escpos')
            if not os_module.path.exists(escpos_dir):
                os_module.makedirs(escpos_dir, exist_ok=True)
            cap_file = os_module.path.join(escpos_dir, 'capabilities.json')
            if not os_module.path.exists(cap_file):
                with open(cap_file, 'w') as f:
                    json.dump({}, f)
            from escpos.printer import Usb
            PRINTER_AVAILABLE = True
        except:
            PRINTER_AVAILABLE = False
except ImportError:
    PRINTER_AVAILABLE = False

# Use application data directory for database and barcodes
def get_app_data_dir():
    """Get user's AppData directory for storing application data"""
    try:
        import sys
        # Use Windows AppData folder for user data (standard Windows location)
        if 'APPDATA' in os.environ:
            app_data = os.environ['APPDATA']
            app_dir = os.path.join(app_data, "IT Asset Manager")
        else:
            # Fallback for systems without APPDATA
            home = os.path.expanduser("~")
            app_dir = os.path.join(home, "AppData", "Roaming", "IT Asset Manager")
    except:
        # Last resort fallback
        home = os.path.expanduser("~")
        app_dir = os.path.join(home, "AppData", "Roaming", "IT Asset Manager")
    
    return app_dir

APP_DATA_DIR = get_app_data_dir()
DB_FILENAME = os.path.join(APP_DATA_DIR, "assets.db")
BARCODE_DIR = os.path.join(APP_DATA_DIR, "barcodes")


def ensure_dirs():
    """Create necessary directories for the application"""
    try:
        # Create main application data directory
        os.makedirs(APP_DATA_DIR, exist_ok=True)
        # Create barcodes subdirectory
        os.makedirs(BARCODE_DIR, exist_ok=True)
    except Exception as e:
        # If we can't create directories, raise an error
        raise Exception(f"Failed to create application directories: {str(e)}")


class AssetDB:
    def __init__(self, db_filename=DB_FILENAME):
        try:
            # Ensure the directory exists before connecting
            db_dir = os.path.dirname(db_filename)
            if db_dir and not os.path.exists(db_dir):
                os.makedirs(db_dir, exist_ok=True)
            
            self.conn = sqlite3.connect(db_filename, check_same_thread=False)
        except Exception as e:
            raise Exception(f"Failed to open database at {db_filename}: {str(e)}")
        self._create_table()

    def _create_table(self):
        c = self.conn.cursor()
        c.execute(
            """
            CREATE TABLE IF NOT EXISTS assets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                asset_tag TEXT UNIQUE,
                type TEXT,
                model TEXT,
                serial TEXT,
                purchase_date TEXT,
                location TEXT,
                assigned_to TEXT,
                hardware_details TEXT,
                troubleshooting TEXT,
                barcode_png TEXT,
                area_manager TEXT,
                user TEXT,
                mobile_number TEXT,
                last_updated TEXT
            )
            """
        )
        c.execute(
            """
            CREATE TABLE IF NOT EXISTS repairs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                asset_tag TEXT,
                device TEXT,
                serial TEXT,
                service_location TEXT,
                contact_person TEXT,
                contact_phone TEXT,
                issue TEXT,
                status TEXT,
                date_sent TEXT,
                notes TEXT,
                last_updated TEXT
            )
            """
        )
        c.execute(
            """
            CREATE TABLE IF NOT EXISTS backup_laptops (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                asset_tag TEXT UNIQUE,
                model TEXT,
                serial TEXT,
                status TEXT,
                location TEXT,
                last_used_by TEXT,
                notes TEXT,
                last_updated TEXT
            )
            """
        )
        self.conn.commit()


    def add_asset(self, asset):
        c = self.conn.cursor()
        asset['last_updated'] = datetime.utcnow().isoformat()
        c.execute(
            """
            INSERT INTO assets (asset_tag,type,model,serial,purchase_date,location,assigned_to,hardware_details,troubleshooting,barcode_png,area_manager,user,mobile_number,last_updated)
            VALUES (:asset_tag,:type,:model,:serial,:purchase_date,:location,:assigned_to,:hardware_details,:troubleshooting,:barcode_png,:area_manager,:user,:mobile_number,:last_updated)
            """,
            asset
        )
        self.conn.commit()
        return c.lastrowid

    def update_asset(self, asset_id, asset):
        c = self.conn.cursor()
        asset['last_updated'] = datetime.utcnow().isoformat()
        asset['id'] = asset_id
        c.execute(
            """
            UPDATE assets SET
              asset_tag=:asset_tag,
              type=:type,
              model=:model,
              serial=:serial,
              purchase_date=:purchase_date,
              location=:location,
              assigned_to=:assigned_to,
              hardware_details=:hardware_details,
              troubleshooting=:troubleshooting,
              barcode_png=:barcode_png,
              area_manager=:area_manager,
              user=:user,
              mobile_number=:mobile_number,
              last_updated=:last_updated
            WHERE id=:id
            """,
            asset
        )
        self.conn.commit()

    def delete_asset(self, asset_id):
        c = self.conn.cursor()
        c.execute("DELETE FROM assets WHERE id=?", (asset_id,))
        self.conn.commit()

    def get_asset(self, asset_id):
        c = self.conn.cursor()
        c.execute("SELECT * FROM assets WHERE id=?", (asset_id,))
        row = c.fetchone()
        return row

    def get_all_assets(self):
        c = self.conn.cursor()
        c.execute("SELECT * FROM assets ORDER BY id DESC")
        rows = c.fetchall()
        return rows

    def find_by_tag(self, asset_tag):
        c = self.conn.cursor()
        c.execute("SELECT * FROM assets WHERE asset_tag=?", (asset_tag,))
        return c.fetchone()

    # Repairs CRUD methods
    def add_repair(self, repair):
        c = self.conn.cursor()
        repair['last_updated'] = datetime.utcnow().isoformat()
        c.execute(
            """
            INSERT INTO repairs (asset_tag, device, serial, service_location, contact_person, 
                               contact_phone, issue, status, date_sent, notes, last_updated)
            VALUES (:asset_tag, :device, :serial, :service_location, :contact_person, 
                   :contact_phone, :issue, :status, :date_sent, :notes, :last_updated)
            """,
            repair
        )
        self.conn.commit()
        return c.lastrowid

    def update_repair(self, repair_id, repair):
        c = self.conn.cursor()
        repair['last_updated'] = datetime.utcnow().isoformat()
        repair['id'] = repair_id
        c.execute(
            """
            UPDATE repairs SET
              asset_tag=:asset_tag,
              device=:device,
              serial=:serial,
              service_location=:service_location,
              contact_person=:contact_person,
              contact_phone=:contact_phone,
              issue=:issue,
              status=:status,
              date_sent=:date_sent,
              notes=:notes,
              last_updated=:last_updated
            WHERE id=:id
            """,
            repair
        )
        self.conn.commit()

    def delete_repair(self, repair_id):
        c = self.conn.cursor()
        c.execute("DELETE FROM repairs WHERE id=?", (repair_id,))
        self.conn.commit()

    def get_repair(self, repair_id):
        c = self.conn.cursor()
        c.execute("SELECT * FROM repairs WHERE id=?", (repair_id,))
        return c.fetchone()

    def get_all_repairs(self):
        c = self.conn.cursor()
        c.execute("SELECT * FROM repairs ORDER BY id DESC")
        return c.fetchall()

    def add_backup_laptop(self, backup):
        c = self.conn.cursor()
        backup['last_updated'] = datetime.utcnow().isoformat()
        c.execute(
            """
            INSERT INTO backup_laptops (asset_tag, model, serial, status, location, last_used_by, notes, last_updated)
            VALUES (:asset_tag, :model, :serial, :status, :location, :last_used_by, :notes, :last_updated)
            """,
            backup
        )
        self.conn.commit()
        return c.lastrowid

    def update_backup_laptop(self, backup_id, backup):
        c = self.conn.cursor()
        backup['last_updated'] = datetime.utcnow().isoformat()
        backup['id'] = backup_id
        c.execute(
            """
            UPDATE backup_laptops SET
              asset_tag=:asset_tag,
              model=:model,
              serial=:serial,
              status=:status,
              location=:location,
              last_used_by=:last_used_by,
              notes=:notes,
              last_updated=:last_updated
            WHERE id=:id
            """,
            backup
        )
        self.conn.commit()

    def delete_backup_laptop(self, backup_id):
        c = self.conn.cursor()
        c.execute("DELETE FROM backup_laptops WHERE id=?", (backup_id,))
        self.conn.commit()

    def get_backup_laptop_by_id(self, backup_id):
        c = self.conn.cursor()
        c.execute("SELECT * FROM backup_laptops WHERE id=?", (backup_id,))
        return c.fetchone()

    def get_backup_laptops(self):
        c = self.conn.cursor()
        c.execute("SELECT * FROM backup_laptops ORDER BY id DESC")
        return c.fetchall()


def section_header(parent, text, bg_color):
    """Create a professional section header"""
    header = Frame(parent, bg=bg_color)
    header.pack(fill=X, padx=0, pady=(12, 0))
    Label(header, text=text, font=('Segoe UI', 10, 'bold'), bg=bg_color, fg="white").pack(anchor="w", padx=12, pady=8)


# Professional color scheme (module level)
PRIMARY_COLOR = "#2C3E50"
SECONDARY_COLOR = "#3498DB"
SUCCESS_COLOR = "#27AE60"
DANGER_COLOR = "#E74C3C"
WARNING_COLOR = "#F39C12"
BG_COLOR = "#ECF0F1"
TEXT_COLOR = "#2C3E50"


def generate_barcode(asset_tag, contact_info=None, out_dir=BARCODE_DIR):
    """
    Generate a Code128 barcode PNG optimized for XP-H500B thermal printer.
    Shows: Barcode + Asset Tag + Contact Info
    Returns path to PNG file.
    """
    try:
        if not asset_tag:
            raise ValueError("asset_tag required to generate barcode")
        os.makedirs(out_dir, exist_ok=True)
        safe_name = "".join(c for c in asset_tag if c.isalnum() or c in ("-", "_"))
        filepath = os.path.join(out_dir, f"{safe_name}.png")
        
        from PIL import Image, ImageDraw, ImageFont
        
        # Code128 encoding
        def encode_code128(text):
            """Code128B encoding"""
            code128_table = ' !"#$%&\'()*+,-./0123456789:;<=>?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\]^_`abcdefghijklmnopqrstuvwxyz{|}~'
            patterns = [
                '11011001100', '11001101100', '11001100110', '10010011000',
                '10010001100', '10001001100', '10011001000', '10011000100',
                '10001100100', '11010011000', '11010001100', '11010001000',
                '10110011000', '10011011000', '10011001100', '10110001100',
                '10001011000', '10010111000', '10010110100', '10110010100',
                '10110010010', '10011010100', '10011010010', '10110101000',
                '10110100100', '10110010010', '10101011000', '10100110100',
                '10010110010', '10101001100', '10100101100', '10010100110',
                '11010010100', '11010010010', '11010001010', '11010100010',
                '10110010010', '10011010010', '10101010100', '10100110010',
                '10010101010', '11010101000', '11010100100', '11010010100',
                '10101101100', '10100110110', '10010110110', '10101011010',
                '10100101110', '10010101110', '10111010100', '10111010010',
                '10111001010', '10110101010', '10101110100', '10101100110',
                '10100110110', '11101011010', '11101001110', '11100101110',
                '11010111010', '11101011100', '11101001100', '11100101100',
                '10111011000', '10111001100', '10110110100', '10110110010',
                '10110001010', '10101111000', '10100111100', '10010111100',
                '11000101110', '11000100110', '10001100110', '11010001110',
                '11010100100', '10010100110', '11101001010', '11100101010',
                '10101100100', '10100010110', '10110101100', '10100110100',
                '10010110100', '10101001110', '10100101110', '10010101110',
                '11101010010', '11100100110', '11010010110', '10101011100',
                '10100101110', '10010110110', '11101010010', '11100100110',
                '10101011100', '10100101110', '10010110110', '11000101011',
                '11000100111', '11000111001', '11000110001', '10011101100',
                '10011100110', '10110110010', '10110110001', '10010110110',
                '11110010010', '11110010100', '10010110110', '11110100100',
                '11110101000', '11110101010', '11110100110', '11110010110',
                '10001101100', '10001100110', '11110010100', '10001100110',
                '11110100010', '11110100100', '11110101000'
            ]
            
            result = '1011'  # Start code
            for char in text:
                if char in code128_table:
                    idx = code128_table.index(char)
                    if idx < len(patterns):
                        result += patterns[idx]
            result += '11100111011'  # Stop code
            return result
        
        # Generate barcode pattern
        barcode_str = encode_code128(asset_tag)
        bar_width = 2
        bar_height = 60  # Optimized for thermal printer
        
        # Create barcode image
        barcode_width = len(barcode_str) * bar_width
        barcode_img = Image.new('RGB', (barcode_width, bar_height), color='white')
        draw_barcode = ImageDraw.Draw(barcode_img)
        
        # Draw bars
        x = 0
        for bit in barcode_str:
            if bit == '1':
                draw_barcode.rectangle([x, 0, x + bar_width, bar_height], fill='black')
            x += bar_width
        
        # Create canvas - optimized for thermal printer width (typically 80mm = ~300px)
        # Need more height for asset tag + contact info
        canvas_height = bar_height + 65 if contact_info else bar_height + 40
        canvas_width = max(barcode_width, 380)
        canvas = Image.new('RGB', (canvas_width, canvas_height), color='white')
        
        # Paste barcode centered
        x_offset = (canvas_width - barcode_width) // 2
        canvas.paste(barcode_img, (x_offset, 0))
        
        # Draw asset tag text and contact info
        draw = ImageDraw.Draw(canvas)
        
        # Try to use a better font
        try:
            font_tag = ImageFont.truetype("arial.ttf", 14)
            font_contact = ImageFont.truetype("arial.ttf", 11)
        except:
            font_tag = ImageFont.load_default()
            font_contact = ImageFont.load_default()
        
        # Draw asset tag
        tag_text = asset_tag
        tag_bbox = draw.textbbox((0, 0), tag_text, font=font_tag)
        tag_width = tag_bbox[2] - tag_bbox[0]
        tag_x = (canvas_width - tag_width) // 2
        draw.text((tag_x, bar_height + 5), tag_text, fill='black', font=font_tag)
        
        # Draw contact info if provided
        if contact_info:
            contact_text = f"Contact: {contact_info}"
            contact_bbox = draw.textbbox((0, 0), contact_text, font=font_contact)
            contact_width = contact_bbox[2] - contact_bbox[0]
            contact_x = (canvas_width - contact_width) // 2
            draw.text((contact_x, bar_height + 30), contact_text, fill='black', font=font_contact)
        
        # Save image
        canvas.save(filepath)
        return filepath
        
    except Exception as e:
        raise Exception(f"Barcode generation failed: {str(e)}")


def print_barcode_to_printer(asset_tag, barcode_png_path, model="", serial="", area_manager="", user="", mobile_number=""):
    """
    Print professional barcode label to XB-H500B thermal printer via USB.
    Returns (success, message).
    """
    if not PRINTER_AVAILABLE:
        return False, "python-escpos not installed"
    
    if not asset_tag:
        return False, "No asset tag provided"
    
    if not barcode_png_path or not os.path.exists(barcode_png_path):
        return False, "Barcode image not found"
    
    try:
        # XB-H500B Vendor ID and Product ID
        p = Usb(0x0456, 0x0808)
        
        # Print barcode image (main focus)
        p.image(barcode_png_path)
        
        # Print asset tag text
        p.text(asset_tag + "\n")
        
        # Print contact number
        if mobile_number:
            p.text("Contact: " + mobile_number + "\n")
        
        p.text("\n")
        
        # Cut the paper
        p.cut()
        p.close()
        
        return True, f"Printed successfully: {asset_tag}"
    except Exception as e:
        return False, f"Print error: {str(e)}"



class AssetApp:
    def __init__(self, root):
        self.root = root
        
        # Set window icon
        icon_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "icon.ico")
        if os.path.exists(icon_path):
            try:
                self.root.iconbitmap(icon_path)
            except:
                pass  # Icon not available, continue without it
        
        ensure_dirs()
        self.db = AssetDB()
        self.selected_id = None
        self.auto_save_enabled = True
        self.auto_save_timer = None

        # Variables
        self.var_tag = StringVar()
        self.var_type = StringVar()
        self.var_model = StringVar()
        self.var_serial = StringVar()
        self.var_handover_date = StringVar()
        self.var_location = StringVar()
        self.var_assigned_to = StringVar()
        self.var_area_manager = StringVar()
        self.var_user = StringVar()
        self.var_mobile = StringVar()
        self.barcode_img = None

        self.build_ui()
        self.refresh_list()

    def build_ui(self):
        # Configure ttk style
        style = ttk.Style()
        style.theme_use('clam')
        style.configure('TLabel', background=BG_COLOR, foreground=TEXT_COLOR, font=('Segoe UI', 9))
        style.configure('Treeview', font=('Segoe UI', 9), rowheight=24)
        style.configure('Treeview.Heading', font=('Segoe UI', 9, 'bold'))
        
        # Create notebook (tabs)
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=BOTH, expand=True, padx=0, pady=0)
        
        # Create tabs
        self.tab_assets = Frame(self.notebook, bg=BG_COLOR)
        self.tab_repairs = Frame(self.notebook, bg=BG_COLOR)
        self.tab_backuplaptops = Frame(self.notebook, bg=BG_COLOR)
        
        self.notebook.add(self.tab_assets, text="Assets")
        self.notebook.add(self.tab_repairs, text="External Repairs")
        self.notebook.add(self.tab_backuplaptops, text="Backup Laptops")
        
        # Build Assets tab
        self.build_assets_tab()
        
        # Build Repairs tab
        self.build_repairs_tab()
        
        # Build Backup Laptops tab
        self.build_backuplaptops_tab()

    def build_assets_tab(self):
        """Build the main assets management tab"""
        # Create main paned window for resizable panels
        paned = ttk.PanedWindow(self.tab_assets, orient='horizontal')
        paned.pack(fill=BOTH, expand=True, padx=0, pady=0)
        
        # LEFT PANEL - FORM
        left_frame = Frame(paned, bg=BG_COLOR, width=420)
        paned.add(left_frame, weight=0)
        
        # Create canvas and scrollbar for left panel
        left_canvas = Canvas(left_frame, bg=BG_COLOR, highlightthickness=0)
        left_scrollbar = ttk.Scrollbar(left_frame, orient='vertical', command=left_canvas.yview)
        left_canvas.configure(yscrollcommand=left_scrollbar.set)
        
        left_canvas.pack(side=LEFT, fill=BOTH, expand=True)
        left_scrollbar.pack(side=RIGHT, fill=Y)
        
        # Create frame inside canvas
        left = Frame(left_canvas, bg=BG_COLOR)
        left_canvas.create_window((0, 0), window=left, anchor="nw")
        
        def on_frame_configure(event=None):
            left_canvas.configure(scrollregion=left_canvas.bbox("all"))
        left.bind("<Configure>", on_frame_configure)
        
        def on_mousewheel(event):
            left_canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        left_canvas.bind_all("<MouseWheel>", on_mousewheel)

        # HEADER
        header = Frame(left, bg=PRIMARY_COLOR)
        header.pack(fill=X, padx=0, pady=0)
        Label(header, text="Asset Information", font=('Segoe UI', 13, 'bold'), bg=PRIMARY_COLOR, fg="white").pack(anchor="w", padx=12, pady=10)

        # Asset Tag
        self._section_label(left, "Asset Tag / Barcode")
        entry_tag = Entry(left, textvariable=self.var_tag, font=('Segoe UI', 10), bg="white", fg=TEXT_COLOR, relief="solid", borderwidth=1)
        entry_tag.pack(fill=X, padx=12, pady=(0, 8))
        entry_tag.bind("<Return>", lambda e: self.on_load_by_tag())
        
        # Barcode buttons row
        btn_frame = Frame(left, bg=BG_COLOR)
        btn_frame.pack(fill=X, padx=12, pady=(0, 12))
        Button(btn_frame, text="Generate", command=self.on_generate_barcode, font=('Segoe UI', 9, 'bold'), 
               bg=SECONDARY_COLOR, fg="white", padx=8, pady=6, relief="flat", cursor="hand2").pack(side=LEFT, padx=(0, 4), fill=X, expand=True)
        Button(btn_frame, text="Load", command=self.on_load_by_tag, font=('Segoe UI', 9, 'bold'),
               bg=SECONDARY_COLOR, fg="white", padx=8, pady=6, relief="flat", cursor="hand2").pack(side=LEFT, padx=(0, 4), fill=X, expand=True)
        print_btn = Button(btn_frame, text="Print", command=self.on_print_barcode, font=('Segoe UI', 9, 'bold'),
                          bg=SECONDARY_COLOR, fg="white", padx=8, pady=6, relief="flat", cursor="hand2")
        print_btn.config(state="disabled" if not PRINTER_AVAILABLE else "normal")
        print_btn.pack(side=LEFT, fill=X, expand=True)

        # DEVICE DETAILS SECTION
        section_header(left, "Device Details", PRIMARY_COLOR)
        self._create_input_field(left, "Type (Laptop/PC/Server/Camera/Printer)", self.var_type)
        self._create_input_field(left, "Model", self.var_model)
        self._create_input_field(left, "Serial", self.var_serial)
        self._create_input_field(left, "Hand over Date", self.var_handover_date)

        # LOCATION & ASSIGNMENT SECTION
        section_header(left, "Location & Assignment", PRIMARY_COLOR)
        self._create_input_field(left, "Location", self.var_location)
        self._create_input_field(left, "Assigned To", self.var_assigned_to)
        self._create_input_field(left, "Area Manager", self.var_area_manager)
        self._create_input_field(left, "User", self.var_user)
        self._create_input_field(left, "Mobile Number", self.var_mobile)

        # DETAILS & NOTES SECTION
        section_header(left, "Details & Notes", PRIMARY_COLOR)
        self._section_label(left, "Hardware Details")
        self.txt_hardware = Text(left, height=4, font=('Segoe UI', 9), bg="white", fg=TEXT_COLOR, relief="solid", borderwidth=1)
        self.txt_hardware.pack(fill=X, padx=12, pady=(0, 10))

        self._section_label(left, "Troubleshooting / Notes")
        self.txt_trouble = Text(left, height=4, font=('Segoe UI', 9), bg="white", fg=TEXT_COLOR, relief="solid", borderwidth=1)
        self.txt_trouble.pack(fill=X, padx=12, pady=(0, 12))

        # ACTION BUTTONS SECTION
        section_header(left, "Actions", PRIMARY_COLOR)
        action_frame = Frame(left, bg=BG_COLOR)
        action_frame.pack(fill=X, padx=12, pady=(0, 12))
        
        Button(action_frame, text="New", command=self.on_new, font=('Segoe UI', 9, 'bold'),
               bg=SECONDARY_COLOR, fg="white", padx=6, pady=7, relief="flat", cursor="hand2").pack(side=LEFT, padx=(0, 4), fill=X, expand=True)
        Button(action_frame, text="Save", command=self.on_save, font=('Segoe UI', 9, 'bold'),
               bg=SUCCESS_COLOR, fg="white", padx=6, pady=7, relief="flat", cursor="hand2").pack(side=LEFT, padx=(0, 4), fill=X, expand=True)
        Button(action_frame, text="Delete", command=self.on_delete, font=('Segoe UI', 9, 'bold'),
               bg=DANGER_COLOR, fg="white", padx=6, pady=7, relief="flat", cursor="hand2").pack(side=LEFT, padx=(0, 4), fill=X, expand=True)
        Button(action_frame, text="Export", command=self.on_export, font=('Segoe UI', 9, 'bold'),
               bg=WARNING_COLOR, fg="white", padx=6, pady=7, relief="flat", cursor="hand2").pack(side=LEFT, fill=X, expand=True)

        # RIGHT PANEL - ASSET LIST
        right = Frame(paned, bg=BG_COLOR)
        paned.add(right, weight=1)
        
        self.build_asset_list_panel(right)
    
    def build_asset_list_panel(self, right):

        # List header
        list_header = Frame(right, bg=PRIMARY_COLOR)
        list_header.pack(fill=X, padx=0, pady=0)
        Label(list_header, text="Asset List", font=('Segoe UI', 13, 'bold'), bg=PRIMARY_COLOR, fg="white").pack(anchor="w", padx=12, pady=10)

        # TreeView with scrollbars
        tree_frame = Frame(right, bg=BG_COLOR)
        tree_frame.pack(fill=BOTH, expand=True, padx=12, pady=12)

        vsb = ttk.Scrollbar(tree_frame, orient='vertical')
        hsb = ttk.Scrollbar(tree_frame, orient='horizontal')

        self.tree = ttk.Treeview(tree_frame, columns=("id", "tag", "type", "model", "location", "assigned", "area_manager", "user", "hardware", "troubleshooting"), 
                                show="headings", yscrollcommand=vsb.set, xscrollcommand=hsb.set, height=20)
        
        vsb.config(command=self.tree.yview)
        hsb.config(command=self.tree.xview)
        
        self.tree.heading("id", text="ID")
        self.tree.heading("tag", text="Asset Tag")
        self.tree.heading("type", text="Type")
        self.tree.heading("model", text="Model")
        self.tree.heading("location", text="Location")
        self.tree.heading("assigned", text="Assigned To")
        self.tree.heading("area_manager", text="Area Manager")
        self.tree.heading("user", text="User")
        self.tree.heading("hardware", text="Hardware Details")
        self.tree.heading("troubleshooting", text="Troubleshooting")
        
        self.tree.column("id", width=45, anchor="center")
        self.tree.column("tag", width=100)
        self.tree.column("type", width=80)
        self.tree.column("model", width=85)
        self.tree.column("location", width=90)
        self.tree.column("assigned", width=95)
        self.tree.column("area_manager", width=110)
        self.tree.column("user", width=90)
        self.tree.column("hardware", width=120)
        self.tree.column("troubleshooting", width=120)
        
        self.tree.grid(row=0, column=0, sticky='nsew')
        vsb.grid(row=0, column=1, sticky='ns')
        hsb.grid(row=1, column=0, sticky='ew')
        
        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)
        
        self.tree.bind("<Double-1>", self.on_tree_double_click)

    def build_repairs_tab(self):
        """Build the external repairs management tab"""
        # Header
        header = Frame(self.tab_repairs, bg=PRIMARY_COLOR)
        header.pack(fill=X, padx=0, pady=0)
        Label(header, text="External Repairs / Service", font=('Segoe UI', 13, 'bold'), bg=PRIMARY_COLOR, fg="white").pack(anchor="w", padx=12, pady=10)
        
        # Create main container
        main_frame = Frame(self.tab_repairs, bg=BG_COLOR)
        main_frame.pack(fill=BOTH, expand=True, padx=12, pady=12)
        
        # Create paned window for repairs form and list
        repairs_paned = ttk.PanedWindow(main_frame, orient='horizontal')
        repairs_paned.pack(fill=BOTH, expand=True)
        
        # LEFT PANEL - Repair Form
        left_repairs = Frame(repairs_paned, bg=BG_COLOR, width=450)
        repairs_paned.add(left_repairs, weight=0)
        
        # Repair canvas and scrollbar
        repair_canvas = Canvas(left_repairs, bg=BG_COLOR, highlightthickness=0)
        repair_scrollbar = ttk.Scrollbar(left_repairs, orient='vertical', command=repair_canvas.yview)
        repair_canvas.configure(yscrollcommand=repair_scrollbar.set)
        
        repair_canvas.pack(side=LEFT, fill=BOTH, expand=True)
        repair_scrollbar.pack(side=RIGHT, fill=Y)
        
        # Create scrollable frame
        repair_form = Frame(repair_canvas, bg=BG_COLOR)
        repair_canvas.create_window((0, 0), window=repair_form, anchor="nw")
        
        def on_repair_frame_configure(event=None):
            repair_canvas.configure(scrollregion=repair_canvas.bbox("all"))
        repair_form.bind("<Configure>", on_repair_frame_configure)
        
        # Repair Form Fields
        self._section_label(repair_form, "Device Information")
        self.var_repair_tag = StringVar()
        self.var_repair_device = StringVar()
        self.var_repair_serial = StringVar()
        self._create_input_field(repair_form, "Asset Tag", self.var_repair_tag)
        self._create_input_field(repair_form, "Device (Laptop/Desktop/etc)", self.var_repair_device)
        self._create_input_field(repair_form, "Serial Number", self.var_repair_serial)
        
        self._section_label(repair_form, "Service Location")
        self.var_repair_location = StringVar()
        self.var_repair_contact_person = StringVar()
        self.var_repair_contact_phone = StringVar()
        self._create_input_field(repair_form, "Service Center / Location", self.var_repair_location)
        self._create_input_field(repair_form, "Contact Person", self.var_repair_contact_person)
        self._create_input_field(repair_form, "Contact Phone", self.var_repair_contact_phone)
        
        self._section_label(repair_form, "Repair Details")
        self.var_repair_issue = StringVar()
        self.var_repair_status = StringVar()
        self.var_repair_date_sent = StringVar()
        self._create_input_field(repair_form, "Issue / Problem", self.var_repair_issue)
        self._create_input_field(repair_form, "Current Status", self.var_repair_status)
        self._create_input_field(repair_form, "Date Sent (YYYY-MM-DD)", self.var_repair_date_sent)
        
        self._section_label(repair_form, "Additional Notes")
        Label(repair_form, text="Notes", font=('Segoe UI', 9, 'bold'), bg=BG_COLOR, fg="#34495E").pack(anchor="w", padx=12, pady=(4, 2))
        self.txt_repair_notes = Text(repair_form, font=('Segoe UI', 9), height=6, bg="white", fg=TEXT_COLOR, relief="solid", borderwidth=1)
        self.txt_repair_notes.pack(fill=BOTH, padx=12, pady=(0, 12))
        
        # Action buttons
        repair_action_frame = Frame(repair_form, bg=BG_COLOR)
        repair_action_frame.pack(fill=X, padx=12, pady=(0, 12))
        
        Button(repair_action_frame, text="New", command=self.on_repair_new, font=('Segoe UI', 9, 'bold'),
               bg=SECONDARY_COLOR, fg="white", padx=6, pady=7, relief="flat", cursor="hand2").pack(side=LEFT, padx=(0, 4), fill=X, expand=True)
        Button(repair_action_frame, text="Save", command=self.on_repair_save, font=('Segoe UI', 9, 'bold'),
               bg=SUCCESS_COLOR, fg="white", padx=6, pady=7, relief="flat", cursor="hand2").pack(side=LEFT, padx=(0, 4), fill=X, expand=True)
        Button(repair_action_frame, text="Delete", command=self.on_repair_delete, font=('Segoe UI', 9, 'bold'),
               bg=DANGER_COLOR, fg="white", padx=6, pady=7, relief="flat", cursor="hand2").pack(side=LEFT, fill=X, expand=True)
        
        # RIGHT PANEL - Repairs List
        right_repairs = Frame(repairs_paned, bg=BG_COLOR)
        repairs_paned.add(right_repairs, weight=1)
        
        # List header
        repairs_list_header = Frame(right_repairs, bg=PRIMARY_COLOR)
        repairs_list_header.pack(fill=X, padx=0, pady=0)
        Label(repairs_list_header, text="Repairs List", font=('Segoe UI', 13, 'bold'), bg=PRIMARY_COLOR, fg="white").pack(anchor="w", padx=12, pady=10)
        
        # TreeView with scrollbars
        repairs_tree_frame = Frame(right_repairs, bg=BG_COLOR)
        repairs_tree_frame.pack(fill=BOTH, expand=True, padx=12, pady=12)
        
        repairs_vsb = ttk.Scrollbar(repairs_tree_frame, orient='vertical')
        repairs_hsb = ttk.Scrollbar(repairs_tree_frame, orient='horizontal')
        
        self.repairs_tree = ttk.Treeview(repairs_tree_frame, columns=("id", "tag", "device", "location", "status", "date_sent", "contact"), 
                                show="headings", yscrollcommand=repairs_vsb.set, xscrollcommand=repairs_hsb.set, height=20)
        
        repairs_vsb.config(command=self.repairs_tree.yview)
        repairs_hsb.config(command=self.repairs_tree.xview)
        
        self.repairs_tree.heading("id", text="ID")
        self.repairs_tree.heading("tag", text="Asset Tag")
        self.repairs_tree.heading("device", text="Device")
        self.repairs_tree.heading("location", text="Service Location")
        self.repairs_tree.heading("status", text="Status")
        self.repairs_tree.heading("date_sent", text="Date Sent")
        self.repairs_tree.heading("contact", text="Contact")
        
        self.repairs_tree.column("id", width=45, anchor="center")
        self.repairs_tree.column("tag", width=90)
        self.repairs_tree.column("device", width=100)
        self.repairs_tree.column("location", width=140)
        self.repairs_tree.column("status", width=120)
        self.repairs_tree.column("date_sent", width=100)
        self.repairs_tree.column("contact", width=100)
        
        self.repairs_tree.grid(row=0, column=0, sticky='nsew')
        repairs_vsb.grid(row=0, column=1, sticky='ns')
        repairs_hsb.grid(row=1, column=0, sticky='ew')
        
        repairs_tree_frame.grid_rowconfigure(0, weight=1)
        repairs_tree_frame.grid_columnconfigure(0, weight=1)
        
        self.repairs_tree.bind("<Double-1>", self.on_repairs_tree_double_click)
        
        # Initialize repairs data
        self.selected_repair_id = None
        self.refresh_repairs_list()

    def build_backuplaptops_tab(self):
        """Build the backup laptops management tab"""
        # Header
        header = Frame(self.tab_backuplaptops, bg=PRIMARY_COLOR)
        header.pack(fill=X, padx=0, pady=0)
        Label(header, text="Backup Laptops", font=('Segoe UI', 13, 'bold'), bg=PRIMARY_COLOR, fg="white").pack(anchor="w", padx=12, pady=10)
        
        # Create main container
        main_frame = Frame(self.tab_backuplaptops, bg=BG_COLOR)
        main_frame.pack(fill=BOTH, expand=True, padx=12, pady=12)
        
        # Create paned window for form and list
        backup_paned = ttk.PanedWindow(main_frame, orient='horizontal')
        backup_paned.pack(fill=BOTH, expand=True)
        
        # LEFT PANEL - Backup Laptops Form
        left_backup = Frame(backup_paned, bg=BG_COLOR, width=450)
        backup_paned.add(left_backup, weight=0)
        
        # Canvas and scrollbar
        backup_canvas = Canvas(left_backup, bg=BG_COLOR, highlightthickness=0)
        backup_scrollbar = ttk.Scrollbar(left_backup, orient='vertical', command=backup_canvas.yview)
        backup_canvas.configure(yscrollcommand=backup_scrollbar.set)
        
        backup_canvas.pack(side=LEFT, fill=BOTH, expand=True)
        backup_scrollbar.pack(side=RIGHT, fill=Y)
        
        # Create scrollable frame
        backup_form = Frame(backup_canvas, bg=BG_COLOR)
        backup_canvas.create_window((0, 0), window=backup_form, anchor="nw")
        
        def on_backup_frame_configure(event=None):
            backup_canvas.configure(scrollregion=backup_canvas.bbox("all"))
        backup_form.bind("<Configure>", on_backup_frame_configure)
        
        # Backup Laptops Form Fields
        self._section_label(backup_form, "Laptop Information")
        self.var_backup_tag = StringVar()
        self.var_backup_model = StringVar()
        self.var_backup_serial = StringVar()
        self._create_input_field(backup_form, "Asset Tag", self.var_backup_tag)
        self._create_input_field(backup_form, "Model", self.var_backup_model)
        self._create_input_field(backup_form, "Serial Number", self.var_backup_serial)
        
        self._section_label(backup_form, "Deployment Information")
        self.var_backup_status = StringVar()
        self.var_backup_location = StringVar()
        self.var_backup_last_used = StringVar()
        self._create_input_field(backup_form, "Status (Available/In Use/Maintenance)", self.var_backup_status)
        self._create_input_field(backup_form, "Location", self.var_backup_location)
        self._create_input_field(backup_form, "Last Used By", self.var_backup_last_used)
        
        self._section_label(backup_form, "Additional Notes")
        Label(backup_form, text="Notes", font=('Segoe UI', 9, 'bold'), bg=BG_COLOR, fg="#34495E").pack(anchor="w", padx=12, pady=(4, 2))
        self.txt_backup_notes = Text(backup_form, font=('Segoe UI', 9), height=6, bg="white", fg=TEXT_COLOR, relief="solid", borderwidth=1)
        self.txt_backup_notes.pack(fill=BOTH, padx=12, pady=(0, 12))
        
        # Action buttons
        backup_action_frame = Frame(backup_form, bg=BG_COLOR)
        backup_action_frame.pack(fill=X, padx=12, pady=(0, 12))
        
        Button(backup_action_frame, text="New", command=self.on_backup_new, font=('Segoe UI', 9, 'bold'),
               bg=SECONDARY_COLOR, fg="white", padx=6, pady=7, relief="flat", cursor="hand2").pack(side=LEFT, padx=(0, 4), fill=X, expand=True)
        Button(backup_action_frame, text="Save", command=self.on_backup_save, font=('Segoe UI', 9, 'bold'),
               bg=SUCCESS_COLOR, fg="white", padx=6, pady=7, relief="flat", cursor="hand2").pack(side=LEFT, padx=(0, 4), fill=X, expand=True)
        Button(backup_action_frame, text="Delete", command=self.on_backup_delete, font=('Segoe UI', 9, 'bold'),
               bg=DANGER_COLOR, fg="white", padx=6, pady=7, relief="flat", cursor="hand2").pack(side=LEFT, fill=X, expand=True)
        
        # RIGHT PANEL - Backup Laptops List
        right_backup = Frame(backup_paned, bg=BG_COLOR)
        backup_paned.add(right_backup, weight=1)
        
        # List header
        backup_list_header = Frame(right_backup, bg=PRIMARY_COLOR)
        backup_list_header.pack(fill=X, padx=0, pady=0)
        Label(backup_list_header, text="Backup Laptops List", font=('Segoe UI', 13, 'bold'), bg=PRIMARY_COLOR, fg="white").pack(anchor="w", padx=12, pady=10)
        
        # TreeView with scrollbars
        backup_tree_frame = Frame(right_backup, bg=BG_COLOR)
        backup_tree_frame.pack(fill=BOTH, expand=True, padx=12, pady=12)
        
        backup_vsb = ttk.Scrollbar(backup_tree_frame, orient='vertical')
        backup_hsb = ttk.Scrollbar(backup_tree_frame, orient='horizontal')
        
        self.backup_tree = ttk.Treeview(backup_tree_frame, columns=("id", "tag", "model", "status", "location", "last_used"), 
                                show="headings", yscrollcommand=backup_vsb.set, xscrollcommand=backup_hsb.set, height=20)
        
        backup_vsb.config(command=self.backup_tree.yview)
        backup_hsb.config(command=self.backup_tree.xview)
        
        self.backup_tree.heading("id", text="ID")
        self.backup_tree.heading("tag", text="Asset Tag")
        self.backup_tree.heading("model", text="Model")
        self.backup_tree.heading("status", text="Status")
        self.backup_tree.heading("location", text="Location")
        self.backup_tree.heading("last_used", text="Last Used By")
        
        self.backup_tree.column("id", width=45, anchor="center")
        self.backup_tree.column("tag", width=100)
        self.backup_tree.column("model", width=120)
        self.backup_tree.column("status", width=120)
        self.backup_tree.column("location", width=120)
        self.backup_tree.column("last_used", width=120)
        
        self.backup_tree.grid(row=0, column=0, sticky='nsew')
        backup_vsb.grid(row=0, column=1, sticky='ns')
        backup_hsb.grid(row=1, column=0, sticky='ew')
        
        backup_tree_frame.grid_rowconfigure(0, weight=1)
        backup_tree_frame.grid_columnconfigure(0, weight=1)
        
        self.backup_tree.bind("<Double-1>", self.on_backup_tree_double_click)
        
        # Initialize backup laptops data
        self.selected_backup_id = None
        self.refresh_backup_laptops_list()

    def _section_label(self, parent, text):
        """Create a section label"""
        Label(parent, text=text, font=('Segoe UI', 9, 'bold'), bg=BG_COLOR, fg="#34495E").pack(anchor="w", padx=12, pady=(8, 4))

    def _create_input_field(self, parent, label_text, var):
        """Create a labeled input field with auto-save binding"""
        Label(parent, text=label_text, font=('Segoe UI', 9, 'bold'), bg=BG_COLOR, fg="#34495E").pack(anchor="w", padx=12, pady=(4, 2))
        entry = Entry(parent, textvariable=var, font=('Segoe UI', 10), bg="white", fg="#2C3E50", relief="solid", borderwidth=1)
        entry.pack(fill=X, padx=12, pady=(0, 8))
        # Bind field changes to auto-save
        var.trace_add('write', self.on_field_change)

    def on_new(self):
        self.selected_id = None
        self.var_tag.set("")
        self.var_type.set("")
        self.var_model.set("")
        self.var_serial.set("")
        self.var_handover_date.set("")
        self.var_location.set("")
        self.var_assigned_to.set("")
        self.var_area_manager.set("")
        self.var_user.set("")
        self.var_mobile.set("")
        self.txt_hardware.delete("1.0", END)
        self.txt_trouble.delete("1.0", END)

    def on_save(self):
        tag = self.var_tag.get().strip()
        if not tag:
            messagebox.showwarning("Validation", "Asset tag / barcode is required.")
            return
        asset = {
            "asset_tag": tag,
            "type": self.var_type.get().strip(),
            "model": self.var_model.get().strip(),
            "serial": self.var_serial.get().strip(),
            "purchase_date": self.var_handover_date.get().strip(),
            "location": self.var_location.get().strip(),
            "assigned_to": self.var_assigned_to.get().strip(),
            "hardware_details": self.txt_hardware.get("1.0", END).strip(),
            "troubleshooting": self.txt_trouble.get("1.0", END).strip(),
            "barcode_png": "",
            "area_manager": self.var_area_manager.get().strip(),
            "user": self.var_user.get().strip(),
            "mobile_number": self.var_mobile.get().strip(),
        }
        try:
            # Generate barcode with contact info
            contact = self.var_mobile.get().strip()
            png_path = generate_barcode(tag, contact_info=contact if contact else None)
            asset["barcode_png"] = png_path
        except Exception as e:
            messagebox.showerror("Barcode Error", f"Could not generate barcode: {e}")
            return

        try:
            if self.selected_id:
                # Update existing asset
                self.db.update_asset(self.selected_id, asset)
                messagebox.showinfo("Saved", "Asset updated.")
            else:
                # Create new asset
                self.db.add_asset(asset)
                messagebox.showinfo("Saved", "Asset added.")
            self.refresh_list()
            self.load_barcode_image(asset["barcode_png"])
        except sqlite3.IntegrityError:
            # Unique constraint failure on asset_tag
            messagebox.showerror("Error", "Asset tag already exists. Use a different tag or delete the existing asset first.")
        except Exception as e:
            messagebox.showerror("Error", f"Error saving: {e}")

    def on_delete(self):
        if not self.selected_id:
            messagebox.showwarning("Delete", "Select an asset first.")
            return
        if messagebox.askyesno("Delete", "Are you sure you want to delete this asset?"):
            try:
                self.db.delete_asset(self.selected_id)
                self.on_new()
                self.refresh_list()
            except Exception as e:
                messagebox.showerror("Error", f"Error deleting: {e}")

    def refresh_list(self):
        for r in self.tree.get_children():
            self.tree.delete(r)
        rows = self.db.get_all_assets()
        for row in rows:
            # row is (id, asset_tag, type, model, serial, purchase_date, location, assigned_to, hardware_details, troubleshooting, barcode_png, area_manager, user, mobile_number, last_updated)
            # Truncate hardware and troubleshooting to first 80 chars for display
            hardware_text = (row[8] or "")[:80].replace("\n", " ")
            troubleshooting_text = (row[9] or "")[:80].replace("\n", " ")
            self.tree.insert("", "end", values=(row[0], row[1], row[2], row[3], row[6], row[7], row[11], row[12], hardware_text, troubleshooting_text))

    def on_tree_double_click(self, event):
        sel = self.tree.selection()
        if not sel:
            return
        item = self.tree.item(sel[0])
        asset_id = item["values"][0]
        self.load_asset(asset_id)

    def load_asset(self, asset_id):
        row = self.db.get_asset(asset_id)
        if not row:
            return
        # Unpack
        self.selected_id = row[0]
        self.var_tag.set(row[1] or "")
        self.var_type.set(row[2] or "")
        self.var_model.set(row[3] or "")
        self.var_serial.set(row[4] or "")
        self.var_handover_date.set(row[5] or "")
        self.var_location.set(row[6] or "")
        self.var_assigned_to.set(row[7] or "")
        self.txt_hardware.delete("1.0", END)
        self.txt_hardware.insert(END, row[8] or "")
        self.txt_trouble.delete("1.0", END)
        self.txt_trouble.insert(END, row[9] or "")
        barcode_png = row[10] or ""
        self.var_area_manager.set(row[11] or "")
        self.var_user.set(row[12] or "")
        self.var_mobile.set(row[13] or "")
        if barcode_png:
            self.load_barcode_image(barcode_png)

    def on_generate_barcode(self):
        tag = self.var_tag.get().strip()
        contact = self.var_mobile.get().strip()
        if not tag:
            messagebox.showwarning("Input required", "Enter an Asset Tag first.")
            return
        try:
            # Generate barcode with contact info (optimized for XP-H500B thermal printer)
            png = generate_barcode(tag, contact_info=contact if contact else None)
            
            messagebox.showinfo("Barcode", f"Barcode generated: {png}")
        except Exception as e:
            messagebox.showerror("Error", f"Could not generate barcode: {e}")

    def on_print_barcode(self):
        tag = self.var_tag.get().strip()
        if not tag:
            messagebox.showwarning("Input required", "Enter an Asset Tag first.")
            return
        
        # Check if barcode image exists
        barcode_path = os.path.join(BARCODE_DIR, f"{tag}.png")
        if not os.path.exists(barcode_path):
            messagebox.showwarning("Barcode not found", "Generate the barcode first before printing.")
            return
        
        model = self.var_model.get().strip()
        serial = self.var_serial.get().strip()
        area_manager = self.var_area_manager.get().strip()
        user = self.var_user.get().strip()
        mobile = self.var_mobile.get().strip()
        
        success, msg = print_barcode_to_printer(tag, barcode_path, model, serial, area_manager, user, mobile)
        if success:
            messagebox.showinfo("Print", msg)
        else:
            messagebox.showerror("Print Error", msg)

    def on_field_change(self, *args):
        """Trigger auto-save when a field changes"""
        if self.auto_save_enabled and self.selected_id:
            # Cancel previous timer if exists
            if self.auto_save_timer:
                self.root.after_cancel(self.auto_save_timer)
            # Schedule auto-save in 2 seconds
            self.auto_save_timer = self.root.after(2000, self.auto_save_asset)

    def auto_save_asset(self):
        """Automatically save current asset data to database"""
        if not self.auto_save_enabled or not self.selected_id:
            return
        
        tag = self.var_tag.get().strip()
        if not tag:
            return
        
        try:
            asset = {
                "asset_tag": tag,
                "type": self.var_type.get().strip(),
                "model": self.var_model.get().strip(),
                "serial": self.var_serial.get().strip(),
                "purchase_date": self.var_handover_date.get().strip(),
                "location": self.var_location.get().strip(),
                "assigned_to": self.var_assigned_to.get().strip(),
                "hardware_details": self.txt_hardware.get("1.0", END).strip(),
                "troubleshooting": self.txt_trouble.get("1.0", END).strip(),
                "area_manager": self.var_area_manager.get().strip(),
                "user": self.var_user.get().strip(),
                "mobile_number": self.var_mobile.get().strip(),
            }
            self.db.update_asset(self.selected_id, asset)
        except Exception as e:
            pass  # Silent auto-save, don't interrupt user

    def on_load_by_tag(self):
        tag = self.var_tag.get().strip()
        if not tag:
            messagebox.showwarning("Input", "Enter a tag to load.")
            return
        row = self.db.find_by_tag(tag)
        if row:
            self.load_asset(row[0])
        else:
            messagebox.showinfo("Not found", "No asset with that tag found.")

    def load_barcode_image(self, png_path):
        # Barcode preview removed - barcode file is still generated and stored
        pass

    def on_export(self):
        rows = self.db.get_all_assets()
        if not rows:
            messagebox.showinfo("Export", "No data to export.")
            return
        # Map rows to DataFrame
        cols = ["id", "asset_tag", "type", "model", "serial", "purchase_date", "location", "assigned_to", "hardware_details", "troubleshooting", "barcode_png", "area_manager", "user", "mobile_number", "last_updated"]
        df = pd.DataFrame(rows, columns=cols)
        f = filedialog.asksaveasfilename(defaultextension=".xlsx", filetypes=[("Excel files", "*.xlsx")])
        if not f:
            return
        try:
            df.to_excel(f, index=False)
            messagebox.showinfo("Exported", f"Exported to {f}")
        except Exception as e:
            messagebox.showerror("Error", f"Error exporting: {e}")

    # ============ Repairs Management Methods ============
    
    def refresh_repairs_list(self):
        """Refresh the repairs list in the TreeView"""
        self.repairs_tree.delete(*self.repairs_tree.get_children())
        rows = self.db.get_all_repairs()
        for row in rows:
            self.repairs_tree.insert("", "end", values=(
                row[0],  # id
                row[1],  # asset_tag
                row[2],  # device
                row[4],  # service_location
                row[8],  # status
                row[9],  # date_sent
                row[5]   # contact_person
            ))

    def on_repairs_tree_double_click(self, event):
        """Load repair record on double-click"""
        selection = self.repairs_tree.selection()
        if selection:
            item = selection[0]
            values = self.repairs_tree.item(item)['values']
            repair_id = values[0]
            self.load_repair(repair_id)

    def load_repair(self, repair_id):
        """Load repair record into form"""
        row = self.db.get_repair(repair_id)
        if row:
            self.selected_repair_id = repair_id
            self.var_repair_tag.set(row[1] or "")
            self.var_repair_device.set(row[2] or "")
            self.var_repair_serial.set(row[3] or "")
            self.var_repair_location.set(row[4] or "")
            self.var_repair_contact_person.set(row[5] or "")
            self.var_repair_contact_phone.set(row[6] or "")
            self.var_repair_issue.set(row[7] or "")
            self.var_repair_status.set(row[8] or "")
            self.var_repair_date_sent.set(row[9] or "")
            self.txt_repair_notes.delete("1.0", END)
            self.txt_repair_notes.insert("1.0", row[10] or "")

    def on_repair_new(self):
        """Clear form for new repair record"""
        self.selected_repair_id = None
        self.var_repair_tag.set("")
        self.var_repair_device.set("")
        self.var_repair_serial.set("")
        self.var_repair_location.set("")
        self.var_repair_contact_person.set("")
        self.var_repair_contact_phone.set("")
        self.var_repair_issue.set("")
        self.var_repair_status.set("")
        self.var_repair_date_sent.set("")
        self.txt_repair_notes.delete("1.0", END)

    def on_repair_save(self):
        """Save repair record"""
        tag = self.var_repair_tag.get().strip()
        device = self.var_repair_device.get().strip()
        
        if not tag or not device:
            messagebox.showwarning("Validation", "Asset Tag and Device are required.")
            return
        
        repair = {
            "asset_tag": tag,
            "device": device,
            "serial": self.var_repair_serial.get().strip(),
            "service_location": self.var_repair_location.get().strip(),
            "contact_person": self.var_repair_contact_person.get().strip(),
            "contact_phone": self.var_repair_contact_phone.get().strip(),
            "issue": self.var_repair_issue.get().strip(),
            "status": self.var_repair_status.get().strip(),
            "date_sent": self.var_repair_date_sent.get().strip(),
            "notes": self.txt_repair_notes.get("1.0", END).strip(),
        }
        
        try:
            if self.selected_repair_id is None:
                self.db.add_repair(repair)
                messagebox.showinfo("Success", "Repair record added.")
            else:
                self.db.update_repair(self.selected_repair_id, repair)
                messagebox.showinfo("Success", "Repair record updated.")
            
            self.refresh_repairs_list()
            self.on_repair_new()
        except Exception as e:
            messagebox.showerror("Error", f"Error saving: {e}")

    def on_repair_delete(self):
        """Delete repair record"""
        if self.selected_repair_id is None:
            messagebox.showwarning("Selection", "Select a repair record to delete.")
            return
        
        if messagebox.askyesno("Confirm", "Delete this repair record?"):
            try:
                self.db.delete_repair(self.selected_repair_id)
                messagebox.showinfo("Success", "Repair record deleted.")
                self.refresh_repairs_list()
                self.on_repair_new()
            except Exception as e:
                messagebox.showerror("Error", f"Error deleting: {e}")

    def refresh_backup_laptops_list(self):
        """Refresh the backup laptops list"""
        rows = self.db.get_backup_laptops()
        self.backup_tree.delete(*self.backup_tree.get_children())
        for row in rows:
            self.backup_tree.insert("", END, values=(row[0], row[1], row[2], row[4], row[5], row[6]))

    def on_backup_tree_double_click(self, event):
        """Load selected backup laptop record"""
        item = self.backup_tree.selection()
        if not item:
            return
        
        row = self.db.get_backup_laptop_by_id(self.backup_tree.item(item[0], 'values')[0])
        if row:
            self.selected_backup_id = row[0]
            self.var_backup_tag.set(row[1] or "")
            self.var_backup_model.set(row[2] or "")
            self.var_backup_serial.set(row[3] or "")
            self.var_backup_status.set(row[4] or "")
            self.var_backup_location.set(row[5] or "")
            self.var_backup_last_used.set(row[6] or "")
            self.txt_backup_notes.delete("1.0", END)
            self.txt_backup_notes.insert("1.0", row[7] or "")

    def on_backup_new(self):
        """Clear form for new backup laptop record"""
        self.selected_backup_id = None
        self.var_backup_tag.set("")
        self.var_backup_model.set("")
        self.var_backup_serial.set("")
        self.var_backup_status.set("")
        self.var_backup_location.set("")
        self.var_backup_last_used.set("")
        self.txt_backup_notes.delete("1.0", END)

    def on_backup_save(self):
        """Save backup laptop record"""
        tag = self.var_backup_tag.get().strip()
        
        if not tag:
            messagebox.showwarning("Validation", "Asset Tag is required.")
            return
        
        backup = {
            "asset_tag": tag,
            "model": self.var_backup_model.get().strip(),
            "serial": self.var_backup_serial.get().strip(),
            "status": self.var_backup_status.get().strip(),
            "location": self.var_backup_location.get().strip(),
            "last_used_by": self.var_backup_last_used.get().strip(),
            "notes": self.txt_backup_notes.get("1.0", END).strip(),
        }
        
        try:
            if self.selected_backup_id is None:
                self.db.add_backup_laptop(backup)
                messagebox.showinfo("Success", "Backup laptop added.")
            else:
                self.db.update_backup_laptop(self.selected_backup_id, backup)
                messagebox.showinfo("Success", "Backup laptop updated.")
            
            self.refresh_backup_laptops_list()
            self.on_backup_new()
        except Exception as e:
            messagebox.showerror("Error", f"Error saving: {e}")

    def on_backup_delete(self):
        """Delete backup laptop record"""
        if self.selected_backup_id is None:
            messagebox.showwarning("Selection", "Select a backup laptop to delete.")
            return
        
        if messagebox.askyesno("Confirm", "Delete this backup laptop?"):
            try:
                self.db.delete_backup_laptop(self.selected_backup_id)
                messagebox.showinfo("Success", "Backup laptop deleted.")
                self.refresh_backup_laptops_list()
                self.on_backup_new()
            except Exception as e:
                messagebox.showerror("Error", f"Error deleting: {e}")


def main():
    # Ensure database and directories are created on startup
    ensure_dirs()
    db = AssetDB()  # This will auto-create tables if they don't exist
    
    root = Tk()
    
    # Get screen dimensions
    screen_width = root.winfo_screenwidth()
    screen_height = root.winfo_screenheight()
    
    # Set window to full screen
    root.state('zoomed')
    
    # Set minimum window size to prevent it from being too small
    root.minsize(800, 600)
    
    # Set title with version info
    root.title("IT Asset Manager v1.0.0")
    
    app = AssetApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
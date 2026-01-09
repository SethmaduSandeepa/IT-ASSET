# IT Asset Manager

A professional Tkinter-based IT Asset Management system with barcode generation, printing, and data export capabilities.

## Features

- **Asset Management**: Add, edit, delete, and manage IT assets
- **Barcode Generation**: Auto-generate Code128 barcodes for assets
- **Barcode Printing**: Print barcodes to XB-H500B thermal printer via USB
- **Barcode Scanning**: Support for keyboard-wedge barcode readers
- **Data Export**: Export asset data to Excel (.xlsx)
- **Asset Details**: Store hardware specifications, troubleshooting notes, and contact information
- **Full Screen UI**: Modern full-screen application interface
- **SQLite Database**: Local persistent data storage

## System Requirements

- Python 3.10 or higher
- Windows, macOS, or Linux
- XB-H500B thermal printer (optional, for barcode printing)
- USB barcode reader (optional, for barcode scanning)

## Installation

### Option 1: Using pip (Recommended)

1. Download the application files
2. Open Command Prompt/Terminal in the application directory
3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Run the application:
```bash
python app.py
```

### Option 2: Create an Executable (Windows)

1. Install PyInstaller:
```bash
pip install pyinstaller
```

2. Create executable:
```bash
pyinstaller --onefile --windowed app.py
```

3. The executable will be in the `dist/` folder

### Option 3: Virtual Environment (Recommended for development)

1. Create virtual environment:
```bash
python -m venv venv
```

2. Activate virtual environment:
   - **Windows**: `venv\Scripts\activate.bat`
   - **macOS/Linux**: `source venv/bin/activate`

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Run the application:
```bash
python app.py
```

## Usage

### Adding an Asset

1. Enter the Asset Tag (unique identifier)
2. Select Type (Laptop/PC/Server/Camera/Printer)
3. Fill in Model, Serial, Hand over Date, Location, Assigned To
4. Add Area Manager, User, and Mobile Number
5. Enter Hardware Details and Troubleshooting notes
6. Click "Save / Update" to save
7. Click "Generate Barcode" to create barcode label
8. Click "Print Barcode" to print to thermal printer

### Loading an Asset

- Use barcode reader to scan (Enter key triggers load)
- Or manually enter Asset Tag and click "Load by Tag"
- Or double-click on asset in the table to load into form

### Exporting Data

- Click "Export to Excel" to save all assets to .xlsx file
- Choose location and filename for export

## Database

- Located in: `assets.db` (SQLite database)
- Auto-created on first run
- Stores: 15 columns including asset details, contact info, and barcode paths

## Barcode Storage

- Barcodes saved in: `barcodes/` folder
- Format: PNG images
- Naming: `{asset_tag}.png`
- Contains: Barcode, asset tag, and contact number

## Thermal Printer Setup

### XB-H500B Configuration

1. Connect printer to USB port
2. Install USB drivers if needed
3. Printer IDs (if needed):
   - Vendor ID: 0x0456
   - Product ID: 0x0808

### Other Printers

Modify vendor and product IDs in `app.py` line 193:
```python
p = Usb(0x0456, 0x0808)  # Replace with your printer IDs
```

## Keyboard Shortcuts

- **Enter key** (in Asset Tag field): Load asset by tag
- **Double-click** (on table row): Load asset into form

## Troubleshooting

### Printer Not Found
- Check USB connection
- Verify printer drivers are installed
- Confirm vendor/product IDs match your printer

### Barcode Scanning Not Working
- Ensure barcode reader is USB/keyboard-compatible
- Reader should emit Enter key after scan
- Check barcode format is Code128

### Database Issues
- Delete `assets.db` to reset database
- Application will create new database on startup

## File Structure

```
it-asset-manager/
├── app.py                 # Main application
├── requirements.txt       # Python dependencies
├── setup.py              # Installation script
├── README.md             # This file
├── assets.db             # SQLite database (auto-created)
└── barcodes/             # Barcode PNG files (auto-created)
```

## License

MIT License - See LICENSE file for details

## Support

For issues or feature requests, please contact your IT department.

## Version History

### v1.0.0 (2026-01-08)
- Initial release
- Core asset management
- Barcode generation and printing
- Excel export
- SQLite database

# IT Asset Manager - Installation Guide for Other Computers

## Quick Install for End Users

### Windows Installation

#### Method 1: Simple Executable (Recommended)
1. **Get the file**: Copy `IT_Asset_Manager.exe` from the installer to the target computer
2. **Create folder**: Right-click on Desktop → New → Folder, name it `IT Asset Manager`
3. **Copy executable**: Move `IT_Asset_Manager.exe` into this folder
4. **Run**: Double-click `IT_Asset_Manager.exe` to launch the application
5. **Create shortcut** (optional): Right-click `IT_Asset_Manager.exe` → Send to → Desktop (create shortcut)

**No installation needed - runs immediately!**

#### Method 2: Full Installation with Shortcut (IT Admins)

1. **Download/Receive**: Get `IT_Asset_Manager.exe`
2. **Create install location**: `C:\Program Files\IT Asset Manager\`
3. **Copy executable**: Place `IT_Asset_Manager.exe` in this folder
4. **Create Start Menu shortcut**:
   - Right-click Start Menu → Open All Apps
   - Create new folder "IT Asset Manager"
   - Right-click in folder → New → Shortcut
   - Point to: `C:\Program Files\IT Asset Manager\IT_Asset_Manager.exe`

### First Launch

When you first run the application:
- A database will be created automatically in your user folder
- Barcodes will be saved to: `%APPDATA%\IT Asset Manager\barcodes\`
- All data is stored locally on your computer

## System Requirements

- **Operating System**: Windows 7 SP1, Windows 10, or Windows 11
- **Disk Space**: 150 MB minimum (includes the executable and sample barcodes)
- **RAM**: 512 MB minimum (1 GB recommended)
- **Internet**: Not required (fully offline capable)

## Features Available

✅ Add and manage IT assets (computers, printers, network devices, etc.)
✅ Generate Code128 barcodes for assets
✅ Print barcodes to thermal printers
✅ Scan barcodes with USB/keyboard-wedge barcode readers
✅ Export asset data to Excel
✅ Import asset data from Excel
✅ Search and filter assets
✅ Track asset history and location

## Optional: Barcode Printer Setup

To print barcodes to a thermal printer:

1. **Connect printer**: Plug in XB-H500B thermal printer via USB
2. **Install drivers**: Download drivers if Windows doesn't auto-detect (usually not needed)
3. **Verify**: Check Device Manager → Ports (COM & LPT) for your printer
4. **In app**: Click "Print Barcode" to print to the connected printer

## Optional: Barcode Scanner Setup

To scan barcodes:

1. **Connect scanner**: Plug in USB barcode scanner
2. **No software needed**: It acts as a keyboard input
3. **In app**: Click "Scan Barcode" and scan a barcode
4. **Data appears**: Asset information auto-loads if barcode matches an asset tag

## Troubleshooting

### Application won't start
- **Error**: "API-MS-WIN-CRT-RUNTIME-L1-1-0.dll not found"
  - **Solution**: Install Visual C++ Runtime: https://support.microsoft.com/en-us/help/2977003
  
### Database not found
- **Error**: Application asks you to select database location
  - **Solution**: Just click "Cancel" - a new database will be created automatically

### Printer not detected
- **Error**: "Printer not available"
  - **Solution**: 
    1. Check USB cable connection
    2. Power cycle the printer
    3. Reinstall printer drivers

### Barcode won't scan
- **Check**: Ensure barcode was generated before attempting scan
- **Try**: Manual asset lookup using "Search Assets" instead

## Network/Shared Installation

For organization-wide deployment:

1. **Create network share**: `\\server\share\IT_Asset_Manager\`
2. **Copy executable**: Place `IT_Asset_Manager.exe` in the share
3. **User setup**: Each user copies `IT_Asset_Manager.exe` to their computer
4. **Alternative**: Create portable installer using deployment tools

## Data Backup

Your data is stored in:
- Database: `%APPDATA%\IT Asset Manager\assets.db`
- Barcodes: `%APPDATA%\IT Asset Manager\barcodes\`

**To backup**: Copy these folders to a USB drive or network location

**To restore**: Copy backed-up files to the same locations on new computer

## Uninstall

Since there's no installer, simply:
1. Delete the `IT Asset Manager` folder
2. Delete the desktop shortcut (if created)
3. Optional: Delete `%APPDATA%\IT Asset Manager\` to remove local data

## Advanced: Command Line

You can launch the application from command line:
```batch
C:\Program Files\IT Asset Manager\IT_Asset_Manager.exe
```

## Support

For issues or questions:
- Check the README.md file included with the application
- Review the BARCODE_PRINTING_GUIDE.md for printing help
- Contact your IT administrator

## Version Information

- **Application**: IT Asset Manager v1.0.0
- **Database**: SQLite (local storage)
- **Platform**: Windows 64-bit

---

**Installation Date**: _____________
**Installed By**: _____________
**Computer Name**: _____________

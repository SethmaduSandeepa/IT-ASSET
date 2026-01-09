# IT Asset Manager - Deployment Guide

## Quick Start for IT Administrators

### Option A: Standard Installation (Recommended)

Perfect for organizations where computers have Python installed.

#### Windows:
1. Copy the entire `it-asset-manager` folder to target computers
2. Right-click `install.bat` and select "Run as administrator"
3. Wait for installation to complete
4. Double-click `run.bat` to launch the application

#### macOS/Linux:
1. Copy the entire `it-asset-manager` folder to target computers
2. Open terminal in the folder
3. Run: `chmod +x install.sh && ./install.sh`
4. To launch: `./venv/bin/python app.py`

### Option B: Standalone Executable (Windows Only)

Perfect for computers without Python installed.

#### Create the executable:
1. On a computer with Python installed:
   ```bash
   pip install pyinstaller
   pyinstaller --onefile --windowed --icon=icon.ico app.py
   ```

2. The executable will be in the `dist/` folder as `IT_Asset_Manager.exe`

3. Copy this single .exe file to target computers
4. No Python or dependencies needed - it runs standalone

#### Distribute the executable:
- Create a folder: `C:\Program Files\IT Asset Manager\`
- Copy `IT_Asset_Manager.exe` into this folder
- Create desktop shortcut pointing to the .exe
- Optional: Create `barcodes/` folder in same directory for storage

### System Requirements

**Minimum:**
- Windows 7 SP1, Windows 10, or newer
- 100 MB disk space
- 512 MB RAM

**For Barcode Printing:**
- XB-H500B thermal printer connected via USB
- Or compatible thermal printer with appropriate vendor/product IDs

**For Barcode Scanning:**
- USB or serial-to-USB barcode reader (keyboard-wedge compatible)

## Network Deployment

### Using Group Policy (Windows Domain):

1. Place the installer on a network share: `\\server\share\it-asset-manager\`
2. Create a Group Policy to run `install.bat` at startup/login
3. Or distribute as an app package using Microsoft Intune or similar

### Portable Installation:

1. Create standalone executable (Option B above)
2. Create a self-extracting archive with WinRAR or 7-Zip
3. Include a README with quick setup instructions

## Troubleshooting Deployment

### Issue: "Python is not recognized"
- Solution: Ensure Python 3.10+ is installed system-wide, or use Option B (standalone .exe)

### Issue: "Missing dependencies"
- Solution: Run `install.bat` again to reinstall dependencies

### Issue: "Permission denied"
- Windows: Run Command Prompt/PowerShell as Administrator
- macOS/Linux: Use `sudo` for install commands

### Issue: "Barcode printer not found"
- Solution: Install printer drivers and check Vendor/Product IDs in app.py

## File Permissions

Ensure the application can write to:
- `./assets.db` (database)
- `./barcodes/` (barcode PNG files)
- `./` (Excel exports)

Grant write permissions to the user running the application.

## Updates and Maintenance

### Updating the Application:

1. **Standard Installation:**
   - Download updated `app.py`
   - Replace existing `app.py` in the installation folder
   - Re-run `install.bat` if dependencies change

2. **Standalone Executable:**
   - Rebuild with `pyinstaller` using updated `app.py`
   - Replace `IT_Asset_Manager.exe` on target computers

### Backing Up Data:

1. Export all assets to Excel regularly via the app
2. Back up `assets.db` database file
3. Back up `barcodes/` folder for generated barcodes

## Performance Optimization

### For Slower Computers:
- Close unnecessary applications
- Ensure 500+ MB free disk space
- Use SSD for faster database access

### For Large Asset Lists (1000+ items):
- Consider splitting into multiple databases
- Export old assets to archive Excel files
- Regularly clean up unused asset records

## Security Considerations

1. **Database Security:**
   - Back up `assets.db` regularly
   - Restrict file access to authorized users
   - Consider encrypting sensitive data

2. **Barcode Integrity:**
   - Keep copies of barcode PNG files
   - Document barcode generation dates
   - Audit barcode access logs

3. **User Access:**
   - Run as non-administrator user if possible
   - Limit database write access to authorized personnel
   - Maintain an audit trail for data exports

## Multi-User Setup

The application uses a local SQLite database. For shared use:

### Option 1: Shared Network Drive
1. Place `assets.db` on a network share
2. Modify `app.py` line 161:
   ```python
   DB_FILENAME = "\\\\server\\share\\assets.db"
   ```

### Option 2: Central Database Server
1. Set up a separate database server (PostgreSQL/MySQL)
2. Modify database connection code in `app.py`
3. Update connection string to point to server

### Option 3: Individual Databases + Sync
1. Each user runs local database
2. Periodically sync Excel exports to a central location
3. Manual reconciliation of changes

## Support & Documentation

- **User Manual:** See README.md
- **Technical Support:** Contact your IT department
- **Bug Reports:** Document and report through official channels
- **Feature Requests:** Submit through IT change management process

## Version Control

Keep track of deployment versions:
- Document which version deployed where
- Maintain changelog of modifications
- Test updates in pilot group before full rollout

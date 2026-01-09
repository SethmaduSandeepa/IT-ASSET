# Creating an Inno Setup Installer for IT Asset Manager

## Prerequisites

### Required Software:
1. **Inno Setup 6** (or higher)
   - Download: https://jrsoftware.org/isdl.php
   - Installation: Run the installer, choose full installation
   - Verify: Look for `ISCC.exe` in installation folder

2. **PyInstaller** (for creating .exe)
   ```bash
   pip install pyinstaller
   ```

3. **Python 3.10+** (for building the executable)

## Step 1: Create the Standalone Executable

### Option A: Automatic (Using build_installer.bat)

```bash
build_installer.bat
```

This will:
1. Check for PyInstaller
2. Create `dist\IT_Asset_Manager.exe`
3. Create the installer using Inno Setup

### Option B: Manual Build

```bash
# Install PyInstaller if not already installed
pip install pyinstaller

# Build executable
pyinstaller --onefile --windowed --name IT_Asset_Manager app.py

# Optional: Add icon
pyinstaller --onefile --windowed --icon=icon.ico --name IT_Asset_Manager app.py
```

Output: `dist\IT_Asset_Manager.exe`

## Step 2: Prepare Files for Installer

Before building the installer, ensure these files exist:

```
it-asset-manager/
├── dist/
│   └── IT_Asset_Manager.exe          (PyInstaller output)
├── barcodes/
│   └── .gitkeep                      (empty marker file)
├── IT_Asset_Manager.iss               (Inno Setup script)
├── IT_Asset_Manager_Standalone.iss    (Advanced version)
├── app.py
├── requirements.txt
├── README.md
├── DEPLOYMENT.md
├── LICENSE.txt
├── icon.ico                           (optional, for installer icon)
└── build_installer.bat
```

### Create Missing Files:

**LICENSE.txt** (if not exists):
```
IT Asset Manager - License

This software is provided as-is without warranty.
[Add your organization's license text here]
```

**barcodes/.gitkeep** (if not exists):
```
(empty file - just touch it or create empty file)
```

**icon.ico** (optional):
- Create a professional 256x256 icon
- Or use a free icon converter online
- Save as `icon.ico` in root folder

## Step 3: Build the Installer

### Using Command Line (Inno Setup Compiler):

```bash
# Path depends on installation location
"C:\Program Files (x86)\Inno Setup 6\ISCC.exe" IT_Asset_Manager.iss

# Or with full output
"C:\Program Files (x86)\Inno Setup 6\ISCC.exe" /Q IT_Asset_Manager.iss
```

### Using GUI (Inno Setup IDE):

1. Open Inno Setup IDE
2. File → Open → Select `IT_Asset_Manager.iss`
3. Build → Compile
4. Setup file created in `setup_output/` folder

### Using Batch Script:

```bash
build_installer.bat
```

## Step 4: Output

After successful build, you'll find:

```
setup_output/
└── IT_Asset_Manager_Setup_1.0.0.exe    (Ready to distribute)
```

## Understanding the Inno Setup Scripts

### IT_Asset_Manager.iss (Simple Version)
- Uses pre-built PyInstaller .exe
- Creates Start Menu shortcuts
- Creates optional Desktop shortcut
- Includes basic uninstall with data preservation option

**Best for:**
- Most users
- Standard deployments
- Smaller installer file

### IT_Asset_Manager_Standalone.iss (Advanced Version)
- Same as above but with:
- Version checking
- Upgrade handling (uninstall old version first)
- Application running detection
- Better error handling
- Log directories
- Detailed uninstall options

**Best for:**
- Enterprise deployments
- Frequent updates
- Multi-user environments

## Installation Behavior

### What the Installer Does:

1. **Checks Prerequisites**
   - Verifies Windows version (10.0+)
   - Checks if app is already running
   - Detects if already installed (upgrade mode)

2. **Copies Files**
   - Main executable
   - Application files
   - Documentation
   - Creates necessary folders

3. **Creates Shortcuts**
   - Start Menu shortcuts
   - Optional Desktop shortcut
   - Uninstall shortcut

4. **Initializes Directories**
   - Creates `barcodes/` folder for PNG files
   - Creates `logs/` folder (optional)
   - Sets proper permissions

5. **Post-Install**
   - Optionally launches application
   - Shows completion message

### Uninstallation:

- Removes all application files
- Asks user about deleting data:
  - Assets database (assets.db)
  - Barcode PNG files (barcodes/ folder)
- Can preserve data for backup

## Customization

### Change Application Name:

In the .iss file, modify:
```
AppName=Your Custom Name
```

### Change Folder Location:

```
DefaultDirName={pf}\Your Folder Name
```

### Change Publisher:

```
AppPublisher=Your Organization
AppPublisherURL=https://yourorg.com
```

### Change Version:

```
AppVersion=1.0.1
OutputBaseFilename=IT_Asset_Manager_Setup_1.0.1
```

### Add Custom Files:

```
[Files]
Source: "your_file.txt"; DestDir: "{app}"; Flags: ignoreversion
```

### Modify Icons:

```
SetupIconFile=your_icon.ico
UninstallIconFile=your_icon.ico
```

## Troubleshooting

### Problem: "ISCC.exe not found"

**Solution:**
1. Install Inno Setup from https://jrsoftware.org/isdl.php
2. Use full path: `"C:\Program Files (x86)\Inno Setup 6\ISCC.exe"`
3. Or add to PATH environment variable

### Problem: "dist\IT_Asset_Manager.exe not found"

**Solution:**
1. Run: `pyinstaller --onefile --windowed --name IT_Asset_Manager app.py`
2. Wait for compilation to complete
3. Verify `dist/` folder exists and contains .exe

### Problem: Icon not showing in installer

**Solution:**
1. Ensure `icon.ico` exists in root folder
2. Use valid .ico format (not .png or .jpg)
3. Recommended size: 256x256 pixels

### Problem: "Could not find SetupSetting"

**Solution:**
- Update IT_Asset_Manager_Standalone.iss to use simpler syntax
- Or use the basic IT_Asset_Manager.iss script instead

### Problem: Permission errors during installation

**Solution:**
1. Run installer as Administrator
2. Or set `PrivilegesRequired=none` in .iss (less secure)

## Distribution

### Single File Distribution:
- Only `IT_Asset_Manager_Setup_1.0.0.exe` is needed
- No dependencies required
- File size: ~50-100MB (depending on Python libraries)

### Network Distribution:
```
\\server\software\IT_Asset_Manager\
└── IT_Asset_Manager_Setup_1.0.0.exe
```

### With Installation Instructions:
Create a README for users:
```
Installation Steps:
1. Download IT_Asset_Manager_Setup_1.0.0.exe
2. Right-click and select "Run as administrator"
3. Follow the installation wizard
4. Click "Finish" to launch the application
```

## Testing the Installer

### Before Distribution:

1. **Clean Test:**
   - Use a virtual machine or test computer
   - Ensure app is not already installed
   - Run installer and verify installation

2. **Upgrade Test:**
   - Install version 1.0.0
   - Install newer version
   - Verify it detects upgrade properly
   - Verify data preservation

3. **Uninstall Test:**
   - Test uninstall process
   - Verify shortcuts removed
   - Test data preservation options
   - Verify no orphaned files

4. **Feature Test:**
   - Launch application from installer
   - Create test asset
   - Generate barcode
   - Export to Excel
   - Verify all features work

## Next Steps

1. Create the .exe: `pyinstaller --onefile --windowed --name IT_Asset_Manager app.py`
2. Run build script: `build_installer.bat`
3. Test installer on clean machine
4. Distribute setup file to users
5. Document installation process for IT team

## Support Resources

- **Inno Setup Documentation:** https://jrsoftware.org/isinfo.php
- **Inno Setup Help:** Built-in help in Inno Setup IDE
- **PyInstaller Docs:** https://pyinstaller.org
- **Examples:** Check Inno Setup Examples folder after installation

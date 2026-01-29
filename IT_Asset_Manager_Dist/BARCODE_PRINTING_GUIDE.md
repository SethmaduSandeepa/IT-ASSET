# Barcode Printing Guide

## Feature Overview

The IT Asset Manager includes professional barcode printing support for the **XB-H500B thermal printer** via USB connection.

## How to Print Barcodes

### Step 1: Add/Load an Asset
1. Enter the **Asset Tag** (e.g., TAG001, ASSET-2024-001)
2. Fill in other details like Type, Model, Serial, etc.
3. Enter **Mobile Number** (will be printed on the label)
4. Click **Save** to save the asset to the database

### Step 2: Generate Barcode
1. Click **Generate Barcode** button
2. A Code128 barcode will be created and displayed in the preview
3. The barcode file is saved as `{AssetTag}.png`

### Step 3: Print to Thermal Printer
1. Connect the XB-H500B printer via USB to your computer
2. Click **Print Barcode** button
3. The label will print with:
   - **Barcode image** (Code128 format)
   - **Asset Tag** (large, bold text)
   - **Contact Mobile Number** (for reference)

## Barcode Label Format

The printed label includes:
```
┌─────────────────────┐
│   [Barcode Image]   │  <- Code128 barcode (300x100 pixels)
│   ASSET-TAG-001     │  <- Asset tag (centered, bold)
│  Contact: 555-0123  │  <- Mobile number (centered, bold)
└─────────────────────┘
```

## Printer Requirements

**Printer Model:** XB-H500B Thermal Receipt Printer
- **Connection:** USB
- **Vendor ID:** 0x0456
- **Product ID:** 0x0808
- **Resolution:** 203 DPI
- **Paper Width:** 80mm (3.15 inches)

## Printer Setup

### Windows Installation
1. Connect printer via USB
2. Download driver from manufacturer (if needed)
3. Printer will appear in Device Manager as "Thermal Printer"
4. Application will auto-detect the printer

### Verify Connection
The app will show "Printer available" status when USB printer is detected.

## Troubleshooting

### Error: "Printer not available"
- Check USB cable connection
- Verify printer is powered on
- Reinstall printer drivers
- Check Device Manager for printer device

### Error: "Barcode not found"
- Click **Generate Barcode** first before printing
- Ensure the barcode file exists in the `barcodes/` folder

### Poor Print Quality
- Clean printer head with supplied cleaning kit
- Verify thermal paper quality
- Check printer temperature settings (usually pre-set to optimal)

## Workflow Example

```
1. Add Asset
   ├─ Asset Tag: PC-DESKTOP-001
   ├─ Type: Computer
   ├─ Model: Dell OptiPlex
   └─ Mobile: 555-0123

2. Generate Barcode
   └─ Creates barcode preview

3. Print Label
   └─ Thermal printer outputs label
```

## Batch Printing

To print multiple assets:
1. Load first asset by tag
2. Generate barcode
3. Print barcode
4. Load next asset
5. Repeat steps 2-4

## Data Persistence

- Barcodes are saved as PNG files in `AppData\Roaming\IT Asset Manager\barcodes\`
- Each barcode is named `{AssetTag}.png`
- Barcodes can be regenerated anytime from the asset record

## Features

✅ Code128 barcode generation
✅ Professional label formatting
✅ Automatic text sizing for clarity
✅ Mobile number integration for quick reference
✅ USB thermal printer support
✅ Error handling and user feedback
✅ Cross-platform compatible

## Print File Location

Generated barcode labels are stored at:
```
C:\Users\[Username]\AppData\Roaming\IT Asset Manager\barcodes\
```

Example files:
```
TAG001.png
PC-DESKTOP-001.png
PRINTER-HP-002.png
```

## Support

For issues or questions, refer to:
- README.md - Application features
- DEPLOYMENT.md - Network setup guide
- LICENSE.txt - Software license

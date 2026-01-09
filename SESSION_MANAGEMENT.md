# Session Management Feature

## Overview
The IT Asset Manager now supports automatic session persistence. When you close the application, your current form state is saved, and when you reopen it, your previous session is automatically restored.

## What Gets Saved

The following information is automatically saved between sessions:

- **Selected Asset ID** - The currently loaded asset
- **Form Fields:**
  - Asset Tag / Barcode
  - Type
  - Model
  - Serial
  - Hand over Date
  - Location
  - Assigned To
  - Area Manager
  - User
  - Mobile Number
  - Hardware Details (text area)
  - Troubleshooting / Notes (text area)

- **Barcode Preview** - If an asset was loaded, the barcode preview is restored

## Session File Location

Sessions are stored in:
- **Windows:** `%APPDATA%\IT Asset Manager\session.json`

The session file is a JSON file containing all the saved form state data.

## When Sessions Are Saved

Sessions are automatically saved:

1. **On Application Close** - When you close the application window
2. **After Saving an Asset** - When you click "Save / Update"
3. **After Creating a New Asset** - When you click "New"
4. **After Loading an Asset** - When you double-click an asset or click "Load by Tag"
5. **After Deleting an Asset** - When you delete an asset

## When Sessions Are Loaded

Sessions are automatically loaded:

1. **On Application Startup** - When you launch the application

The session is loaded immediately after the UI is built but before the asset list is refreshed, ensuring all your previous data is restored.

## Manual Session Management

To clear your session:
1. Delete the `session.json` file from `%APPDATA%\IT Asset Manager\` directory
2. Restart the application

## Benefits

- **Continuity** - Resume your work exactly where you left off
- **Efficiency** - No need to reload assets you were working on
- **Automatic** - Sessions are saved without any manual intervention required
- **Non-Intrusive** - Does not affect the main database; only saves temporary UI state

## Technical Implementation

- Added `json` module import for session serialization
- Added `SESSION_FILE` constant pointing to the session storage location
- Added three new methods to `AssetApp` class:
  - `save_session()` - Saves current form state to JSON file
  - `load_session()` - Restores form state from JSON file
  - `on_closing()` - Handles graceful application shutdown with session saving
- Modified application lifecycle methods to call `save_session()` at appropriate times

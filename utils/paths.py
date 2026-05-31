# utils/paths.py
import os
import sys

def get_resource_path(relative_path=""):
    """
    Get the absolute path to a resource. Works for development and PyInstaller (onefile and onedir).
    """
    if getattr(sys, 'frozen', False):
        # Running inside PyInstaller bundle
        # sys._MEIPASS is the temp folder for onefile, or the main directory/_internal directory for onedir
        base_path = getattr(sys, '_MEIPASS', os.path.dirname(sys.executable))
    else:
        # Running in normal python development mode
        # The file utils/paths.py is inside utils/, so parent directory is the project root
        base_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        
    return os.path.abspath(os.path.join(base_path, relative_path))


def get_db_path():
    """
    Get the path to the persistent SQLite database.
    For compiled executables, store the database file next to the .exe file (persistent, easy backups).
    For development, store it in the project root folder.
    """
    if getattr(sys, 'frozen', False):
        # Running as executable, place next to the .exe file
        exe_dir = os.path.dirname(sys.executable)
        return os.path.join(exe_dir, "village_data.db")
    else:
        # Running in development
        base_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        return os.path.join(base_path, "village_data.db")

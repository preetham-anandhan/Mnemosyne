"""
Banner printing utility for Mnemosyne.

This module provides functions for displaying ASCII art banners
for the Mnemosyne application.
"""


def print_banner():
    """Print ASCII art banner for Mnemosyne."""
    banner = r"""

  __  __ _   _ _____ __  __  ___  ______   ___   _ _____
 |  \/  | \ | | ____|  \/  |/ _ \/ ___\ \ / / \ | | ____|
 | |\/| |  \| |  _| | |\/| | | | \___ \\ V /|  \| |  _|
 | |  | | |\  | |___| |  | | |_| |___) || | | |\  | |___
 |_|  |_|_| \_|_____|_|  |_|\___/|____/ |_| |_| \_|_____|

    Mnemosyne - Context-Aware Personal AI Assistant
    """
    print(banner)
    print("=" * 60)

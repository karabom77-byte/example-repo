# Shoe Inventory Management System

A Python command-line application for managing warehouse shoe stock backed by a local `inventory.txt` data file.

## Features
- **Load & Save Data:** Automatically reads shoe records from `inventory.txt` and saves updates back to the file.
- **Add New Stock:** Captures new shoe entries with validation for unique 5-digit SKU codes and non-negative prices and quantities.
- **View Inventory:** Displays all available shoes in a structured, readable format.
- **Restock Lowest Item:** Identifies the shoe with the lowest stock quantity and allows you to update its inventory count.
- **Search by SKU:** Quickly looks up and displays details for a specific shoe using its SKU code.
- **Calculate Stock Value:** Computes the total monetary value (`cost × quantity`) for each shoe item in stock.
- **Highest Stock Alert:** Finds the shoe with the highest quantity available and marks it as being on sale.

## How to Run
1. Ensure `inventory.py` and `inventory.txt` are in the same directory.
2. Open your terminal in the project folder and run:
   ```bash
   python inventory.py

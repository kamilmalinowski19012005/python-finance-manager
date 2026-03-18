# Python Finance Manager

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
[![Tkinter](https://img.shields.io/badge/GUI-Tkinter-lightgrey.svg)]()
[![SQLite](https://img.shields.io/badge/Database-SQLite3-green.svg)]()

> Python Finance Manager is a project I made in order to learn usage of Python's Tkinter and SQLite. It allows for easy storage of finance information and analysis data through visual graphs .*

![Usage demo](assets/pfm_screenshot1.PNG)
![Graph demo](assets/pfm_screenshot2.PNG)

## About the project
I developed this project after my second semester of college to expand my basic Python skills into building complete, standalone GUI applications. I chose Python for this task because its rich ecosystem allows for rapid development and provides excellent tools for data visualization, making graph generation much more efficient than in lower-level languages like C++.

## Main function
* SQLite database with expenses and their type.
* Tkinter GUI, featuring right-click context menus for easy data entry.
* Data visualisation (built-in pie and line charts).
* CSV Export.

## Technologies
* **Language:** Python 3
* **GUI Framework:** Tkinter
* **Database:** SQLite3
* **Libraries:** `matplotlib`, `csv`, `datetime`

**Project Structure:**
* `gui.py` - Main application window and UI layout.
* `utility.py` - Database connection and CRUD operations.
* `graphs.py` - Matplotlib integration for drawing charts.
* `export_csv.py` - Handling data export to CSV format.
* `database.py` - Initial database setup script.

### Prerequisites
Make sure you have Python 3 installed on your system.

### 1. Clone the repository
```bash
git clone [https://github.com/YourUsername/YourRepository.git](https://github.com/YourUsername/YourRepository.git)
cd YourRepository

# PhonePe Pulse Project - Setup Guide

This guide provides detailed step-by-step instructions for setting up and running the PhonePe Pulse Transaction Insights project.

## Table of Contents
1. [System Requirements](#system-requirements)
2. [Installation Steps](#installation-steps)
3. [Database Setup](#database-setup)
4. [Running the Application](#running-the-application)
5. [Troubleshooting](#troubleshooting)
6. [Configuration Options](#configuration-options)

## System Requirements

### Minimum Requirements
- **Operating System**: Windows 10, macOS 10.14+, or Linux (Ubuntu 18.04+)
- **Python**: 3.8 or higher
- **RAM**: 4GB minimum, 8GB recommended
- **Disk Space**: 2GB free space
- **Internet**: Required for initial data download

### Software Dependencies
- Git
- Python 3.8+
- pip (Python package manager)

## Installation Steps

### Step 1: Install Python

#### Windows
1. Download Python from [python.org](https://www.python.org/downloads/)
2. Run the installer
3. **Important**: Check "Add Python to PATH" during installation
4. Verify installation:
   ```bash
   python --version
   ```

#### macOS
```bash
# Using Homebrew
brew install python@3.11

# Verify
python3 --version
```

#### Linux (Ubuntu/Debian)
```bash
sudo apt update
sudo apt install python3.11 python3-pip python3-venv
python3 --version
```

### Step 2: Clone the Repository

```bash
# Clone your project repository
git clone <your-repository-url>
cd pph_pe

# Verify the structure
ls -la
```

### Step 3: Create Virtual Environment

Creating a virtual environment is **strongly recommended** to avoid dependency conflicts.

#### Windows
```bash
python -m venv venv
venv\Scripts\activate
```

#### macOS/Linux
```bash
python3 -m venv venv
source venv/bin/activate
```

You should see `(venv)` in your command prompt when activated.

### Step 4: Install Dependencies

```bash
# Upgrade pip first
pip install --upgrade pip

# Install project dependencies
pip install -r requirements.txt

# Verify installation
pip list
```

### Step 5: Verify PhonePe Data

The PhonePe Pulse data should already be cloned in `phonepe_data/` directory.

```bash
# Check if data exists
ls phonepe_data/data/

# If not present, clone it
git clone https://github.com/PhonePe/pulse.git phonepe_data
```

## Database Setup

### Option 1: SQLite (Recommended for Development)

SQLite requires no additional setup - it's included with Python.

```bash
# Extract and load data
python src/database_loader.py
```

This will:
1. Create `phonepe_pulse.db` in the project root
2. Extract data from JSON files
3. Load data into database tables
4. Show summary statistics

**Expected Time**: 5-10 minutes depending on system performance

### Option 2: MySQL Setup

If you prefer MySQL:

1. **Install MySQL**
   ```bash
   # Ubuntu/Debian
   sudo apt install mysql-server

   # macOS
   brew install mysql
   ```

2. **Create Database**
   ```bash
   mysql -u root -p
   ```

   ```sql
   CREATE DATABASE phonepe_pulse;
   CREATE USER 'phonepe_user'@'localhost' IDENTIFIED BY 'your_password';
   GRANT ALL PRIVILEGES ON phonepe_pulse.* TO 'phonepe_user'@'localhost';
   FLUSH PRIVILEGES;
   EXIT;
   ```

3. **Update .env file**
   ```bash
   cp .env.example .env
   ```

   Edit `.env`:
   ```
   DB_TYPE=mysql
   DB_HOST=localhost
   DB_PORT=3306
   DB_NAME=phonepe_pulse
   DB_USER=phonepe_user
   DB_PASSWORD=your_password
   ```

4. **Run schema**
   ```bash
   mysql -u phonepe_user -p phonepe_pulse < database/schema.sql
   ```

### Option 3: PostgreSQL Setup

1. **Install PostgreSQL**
   ```bash
   # Ubuntu/Debian
   sudo apt install postgresql postgresql-contrib

   # macOS
   brew install postgresql
   ```

2. **Create Database**
   ```bash
   sudo -u postgres psql
   ```

   ```sql
   CREATE DATABASE phonepe_pulse;
   CREATE USER phonepe_user WITH PASSWORD 'your_password';
   GRANT ALL PRIVILEGES ON DATABASE phonepe_pulse TO phonepe_user;
   \q
   ```

3. **Update .env and run migration**

## Running the Application

### Start the Data Extraction (First Time Only)

```bash
python src/database_loader.py
```

**Output should show**:
```
Creating database schema...
Extracting data from JSON files...
Extracting aggregated transaction data...
Extracted 45,678 aggregated transaction records
...
Loading data into database...
Successfully loaded data into aggregated_transaction
...
DATABASE LOADING SUMMARY
aggregated_transaction                : 45,678 records
...
Data loading completed successfully!
```

### Launch the Streamlit Dashboard

```bash
streamlit run app.py
```

**Expected Output**:
```
You can now view your Streamlit app in your browser.

Local URL: http://localhost:8501
Network URL: http://192.168.1.x:8501
```

### Access the Dashboard

1. Open your web browser
2. Navigate to `http://localhost:8501`
3. The dashboard should load automatically

## Troubleshooting

### Issue: "Module not found" Error

**Solution**:
```bash
# Ensure virtual environment is activated
source venv/bin/activate  # macOS/Linux
venv\Scripts\activate      # Windows

# Reinstall dependencies
pip install -r requirements.txt
```

### Issue: "Database not found" Error

**Solution**:
```bash
# Run the data loader
python src/database_loader.py
```

### Issue: Streamlit Port Already in Use

**Solution**:
```bash
# Use a different port
streamlit run app.py --server.port 8502
```

### Issue: Data Extraction Taking Too Long

**Possible Causes**:
- Large dataset (9,000+ files)
- Slow disk I/O
- Limited RAM

**Solutions**:
- Be patient - first run takes 5-10 minutes
- Close other applications
- Monitor with:
  ```bash
  # Watch progress in real-time
  python src/database_loader.py 2>&1 | tee extraction.log
  ```

### Issue: Plotly Charts Not Displaying

**Solution**:
```bash
# Clear Streamlit cache
streamlit cache clear

# Restart the app
streamlit run app.py
```

### Issue: Permission Denied Errors

**Solution**:
```bash
# Ensure proper permissions
chmod +x src/*.py

# Check database file permissions
ls -la phonepe_pulse.db
```

## Configuration Options

### Customizing Database Location

Edit `src/database_loader.py`:
```python
# Change default path
loader = DatabaseLoader(db_path="/path/to/your/database.db")
```

### Customizing Data Path

Edit `src/data_extraction.py`:
```python
# Change default data path
extractor = PhonePeDataExtractor(data_path="/path/to/phonepe/data")
```

### Streamlit Configuration

Create `.streamlit/config.toml`:
```toml
[server]
port = 8501
headless = true

[theme]
primaryColor = "#5f259f"
backgroundColor = "#ffffff"
secondaryBackgroundColor = "#f0f2f6"
textColor = "#262730"
```

## Verifying Installation

Run this verification script:

```bash
python -c "
import pandas as pd
import streamlit as st
import plotly.express as px
import sqlite3
from pathlib import Path

print('✓ All dependencies imported successfully')
print('✓ Python version:', pd.__version__)
print('✓ Streamlit version:', st.__version__)

# Check data
if Path('phonepe_data/data').exists():
    print('✓ PhonePe data directory found')
else:
    print('✗ PhonePe data directory NOT found')

# Check database
if Path('phonepe_pulse.db').exists():
    print('✓ Database file found')
    conn = sqlite3.connect('phonepe_pulse.db')
    cursor = conn.cursor()
    cursor.execute('SELECT name FROM sqlite_master WHERE type=\"table\"')
    tables = cursor.fetchall()
    print(f'✓ Database has {len(tables)} tables')
    conn.close()
else:
    print('✗ Database file NOT found - run data extraction')
"
```

## Performance Optimization

### For Faster Data Loading

1. **Use SSD**: Store database on SSD for faster I/O
2. **Increase RAM**: More RAM = faster pandas operations
3. **Close Other Apps**: Free up system resources
4. **Use Database Indexes**: Already configured in schema

### For Faster Dashboard

1. **Cache Data**: Streamlit caching is already implemented
2. **Limit Data Range**: Use year/quarter filters
3. **Use Sampling**: For very large datasets, implement sampling

## Next Steps

After successful setup:

1. **Explore the Dashboard**: Navigate through all pages
2. **Run Sample Queries**: Try the predefined queries
3. **Analyze Data**: Look for insights in your specific area of interest
4. **Customize**: Modify queries and visualizations as needed
5. **Document Findings**: Use the export feature to save results

## Getting Help

If you encounter issues:

1. Check the [README.md](README.md) for general information
2. Review error messages carefully
3. Search for similar issues online
4. Check Python/package versions
5. Open an issue in the repository

## Maintenance

### Updating Data

To refresh with latest PhonePe data:

```bash
cd phonepe_data
git pull origin master
cd ..
python src/database_loader.py
```

### Backing Up Database

```bash
# SQLite
cp phonepe_pulse.db phonepe_pulse_backup.db

# MySQL
mysqldump -u phonepe_user -p phonepe_pulse > backup.sql

# PostgreSQL
pg_dump phonepe_pulse > backup.sql
```

---

**Last Updated**: November 2024
**Version**: 1.0.0

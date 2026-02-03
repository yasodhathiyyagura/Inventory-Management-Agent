# Inventory Management Agent

A Python-based intelligent inventory management system that uses demand forecasting and automated reorder recommendations to optimize warehouse inventory levels.

## 📋 Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Architecture](#architecture)
- [Installation](#installation)
- [Usage](#usage)
- [Project Structure](#project-structure)
- [Modules](#modules)
- [API Endpoints](#api-endpoints)
- [Configuration](#configuration)

## 🎯 Overview

The Inventory Management Agent is an automated system designed to:
- Monitor warehouse inventory levels in real-time
- Forecast future demand using statistical methods
- Generate intelligent reorder recommendations
- Provide a web-based dashboard for inventory analysis
- Compress inventory data for efficient storage

## ✨ Features

- **Data Compression**: Efficient storage using zlib compression for inventory data
- **Demand Forecasting**: Multiple forecasting methods including:
  - Moving Average
  - Linear Regression
  - Weighted Moving Average
- **Automated Reorder Logic**: Intelligent calculation of reorder quantities based on:
  - Current stock levels
  - Forecasted demand
  - Reorder thresholds
  - Safety stock requirements
- **Web Interface**: Modern Flask-based web application with:
  - Real-time inventory analysis
  - Low stock alerts
  - Reorder recommendations
  - JSON API endpoints

## 🏗️ Architecture

The system follows a modular architecture:

```
┌─────────────────┐
│   Flask App     │  (Web Interface)
│     (app.py)    │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Inventory Agent │  (Core Logic)
│(inventory_agent)│
└────────┬────────┘
         │
    ┌────┴────┐
    ▼         ▼
┌─────────┐ ┌──────────────┐
│Compress │ │ Forecasting  │
│  Module │ │   Module     │
└─────────┘ └──────────────┘
    │              │
    ▼              ▼
┌─────────────────────────┐
│   Compressed Data        │
│  (compressed_inventory)  │
└─────────────────────────┘
```

### Workflow

1. **Data Loading**: Inventory data is loaded from compressed zlib file
2. **Demand Forecasting**: Each product's demand is forecasted using selected method
3. **Analysis**: Current stock is compared with reorder levels and forecasted demand
4. **Recommendations**: Reorder quantities are calculated for products needing restocking
5. **Display**: Results are presented through web interface or API

## 📦 Installation

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

### Steps

1. **Clone or navigate to the project directory:**
   ```bash
   cd inventory-management-agent
   ```

2. **Install required dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Verify installation:**
   ```bash
   python -c "import flask, numpy; print('Dependencies installed successfully')"
   ```

## 🚀 Usage

### Running the Web Application

1. **Start the Flask server:**
   ```bash
   python app.py
   ```

2. **Access the web interface:**
   Open your browser and navigate to:
   ```
   http://127.0.0.1:5000
   ```

3. **View API results (JSON):**
   ```
   http://127.0.0.1:5000/api/analysis
   ```

### Using the Agent Programmatically

```python
from agent.inventory_agent import InventoryAgent
from pathlib import Path

# Initialize the agent
inventory_file = "data/compressed_inventory.zlib"
agent = InventoryAgent(inventory_file, forecasting_method="moving_average")

# Run full analysis
results = agent.run_full_analysis(safety_stock_days=7)

# Access results
print(f"Total products: {results['total_products']}")
print(f"Low stock items: {results['low_stock_count']}")

# Get specific recommendations
for item in results['low_stock_items']:
    print(f"{item['product_name']}: Reorder {item['recommended_reorder_quantity']} units")
```

### Compressing Inventory Data

```python
from agent.compression import compress_csv_to_zlib

# Compress CSV to zlib format
compress_csv_to_zlib("data/inventory.csv", "data/compressed_inventory.zlib")
```

### Using Forecasting Methods

```python
from agent.forecasting import forecast_demand

product_data = {
    'product_id': 'P001',
    'daily_sales': 12.0
}

# Moving average forecast
forecast_ma = forecast_demand(product_data, method="moving_average")

# Linear regression forecast
forecast_lr = forecast_demand(product_data, method="linear_regression")

# Weighted moving average forecast
forecast_wma = forecast_demand(product_data, method="weighted_moving_average")
```

## 📁 Project Structure

```
inventory-management-agent/
│
├── data/
│   ├── inventory.csv              # Source inventory data (CSV format)
│   └── compressed_inventory.zlib  # Compressed inventory data
│
├── agent/
│   ├── compression.py             # Data compression/decompression utilities
│   ├── forecasting.py             # Demand forecasting algorithms
│   └── inventory_agent.py         # Main inventory management agent
│
├── app.py                          # Flask web application
├── requirements.txt                # Python dependencies
├── README.md                       # This file
└── documentation.pdf               # Technical documentation
```

## 🔧 Modules

### `compression.py`
Handles compression and decompression of inventory data:
- `compress_csv_to_zlib()`: Compress CSV to zlib format
- `decompress_zlib_to_csv()`: Decompress zlib back to CSV
- `load_inventory_from_zlib()`: Load inventory data directly from compressed file

### `forecasting.py`
Implements demand forecasting methods:
- `moving_average_forecast()`: Simple moving average method
- `linear_regression_forecast()`: Linear regression-based forecasting
- `weighted_moving_average_forecast()`: Weighted moving average (recent data weighted higher)
- `forecast_demand()`: Main function to forecast using specified method

### `inventory_agent.py`
Core inventory management logic:
- `InventoryAgent` class: Main agent class
- `load_inventory()`: Load data from compressed file
- `forecast_all_demand()`: Forecast demand for all products
- `generate_reorder_recommendations()`: Generate reorder suggestions
- `run_full_analysis()`: Execute complete analysis pipeline

## 🌐 API Endpoints

### GET `/`
Returns HTML dashboard with inventory analysis.

### GET `/api/analysis`
Returns JSON response with complete inventory analysis:
```json
{
  "status": "success",
  "total_products": 15,
  "low_stock_count": 3,
  "recommendations": [...],
  "low_stock_items": [...]
}
```

## ⚙️ Configuration

### Forecasting Methods
Available methods in `forecasting.py`:
- `"moving_average"`: 7-day moving average (default)
- `"linear_regression"`: Linear trend analysis
- `"weighted_moving_average"`: Weighted average favoring recent data

### Safety Stock
Configure safety stock days in `run_full_analysis()`:
```python
results = agent.run_full_analysis(safety_stock_days=7)  # Default: 7 days
```

### Inventory Data Format
The `inventory.csv` file should contain:
- `product_id`: Unique product identifier
- `product_name`: Product name
- `current_stock`: Current inventory quantity
- `daily_sales`: Average daily sales
- `reorder_level`: Minimum stock level before reordering

## 📊 Example Output

The web interface displays:
- **Statistics Dashboard**: Total products, low stock count, items needing reorder
- **Low Stock Alerts**: Products requiring immediate attention
- **Complete Analysis Table**: All products with stock status and recommendations

## 🔍 Troubleshooting

### Issue: File not found errors
- Ensure `compressed_inventory.zlib` exists in `data/` directory
- Run `python agent/compression.py` to generate the compressed file

### Issue: Import errors
- Verify all dependencies are installed: `pip install -r requirements.txt`
- Check Python version: `python --version` (should be 3.8+)

### Issue: Flask app not starting
- Check if port 5000 is available
- Modify port in `app.py` if needed: `app.run(port=5001)`

## 📝 License

This project is provided as-is for educational and demonstration purposes.

## 👥 Contributing

Contributions are welcome! Please ensure:
- Code follows PEP 8 style guidelines
- Functions are well-documented
- New features include appropriate tests

## 📧 Support

For issues or questions, please refer to the technical documentation in `documentation.pdf`.

---

**Version**: 1.0.0  
**Last Updated**: 2026

"""
Flask application for Inventory Management Agent.

This is a minimal Flask web application that runs the inventory agent
and displays the analysis results through a web interface.
"""

from flask import Flask, render_template_string, jsonify, request, redirect, url_for
from pathlib import Path
from agent.inventory_agent import InventoryAgent
from agent.compression import load_inventory_from_csv_string

app = Flask(__name__)

# HTML template for the web interface
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Inventory Management Agent</title>

    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        .container {
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 10px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.3);
            padding: 30px;
        }
        h1 {
            color: #333;
            margin-bottom: 10px;
            text-align: center;
        }
        .subtitle {
            text-align: center;
            color: #666;
            margin-bottom: 30px;
        }
        .stats {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }
        .stat-card {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 20px;
            border-radius: 8px;
            text-align: center;
        }
        .stat-card h3 {
            font-size: 14px;
            opacity: 0.9;
            margin-bottom: 10px;
        }
        .stat-card .value {
            font-size: 32px;
            font-weight: bold;
        }
        .section {
            margin-bottom: 30px;
        }
        .section h2 {
            color: #333;
            margin-bottom: 15px;
            padding-bottom: 10px;
            border-bottom: 2px solid #667eea;
        }
        table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 10px;
        }
        th, td {
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid #ddd;
        }
        th {
            background-color: #667eea;
            color: white;
            font-weight: 600;
        }
        tr:hover {
            background-color: #f5f5f5;
        }
        .status-low {
            background-color: #ffebee;
            color: #c62828;
            padding: 5px 10px;
            border-radius: 4px;
            font-weight: bold;
        }
        .status-ok {
            background-color: #e8f5e9;
            color: #2e7d32;
            padding: 5px 10px;
            border-radius: 4px;
            font-weight: bold;
        }
        .reorder-qty {
            color: #1976d2;
            font-weight: bold;
        }
        .no-data {
            text-align: center;
            color: #999;
            padding: 40px;
        }
        .upload-section {
            background: #f8f9fa;
            padding: 25px;
            border-radius: 8px;
            margin-bottom: 30px;
            border: 2px dashed #667eea;
        }
        .upload-form {
            display: flex;
            gap: 15px;
            align-items: center;
            flex-wrap: wrap;
        }
        .file-input-wrapper {
            flex: 1;
            min-width: 200px;
        }
        input[type="file"] {
            width: 100%;
            padding: 10px;
            border: 1px solid #ddd;
            border-radius: 4px;
            background: white;
            cursor: pointer;
        }
        .btn {
            padding: 12px 24px;
            border: none;
            border-radius: 4px;
            cursor: pointer;
            font-size: 16px;
            font-weight: 600;
            transition: all 0.3s;
        }
        .btn-primary {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
        }
        .btn-primary:hover {
            transform: translateY(-2px);
            box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
        }
        .btn-secondary {
            background: #6c757d;
            color: white;
        }
        .btn-secondary:hover {
            background: #5a6268;
        }
        .message {
            padding: 12px;
            border-radius: 4px;
            margin-bottom: 20px;
        }
        .message-success {
            background: #d4edda;
            color: #155724;
            border: 1px solid #c3e6cb;
        }
        .message-error {
            background: #f8d7da;
            color: #721c24;
            border: 1px solid #f5c6cb;
        }
        .loading {
            display: none;
            text-align: center;
            padding: 20px;
            color: #667eea;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>📦 Inventory Management Agent</h1>
        <p class="subtitle">Automated Demand Forecasting & Reorder Recommendations</p>
        
        <!-- CSV Upload Section -->
        <div class="upload-section">
            <h2 style="margin-bottom: 15px; color: #333;">📤 Upload Inventory CSV</h2>
            <form action="/upload" method="post" enctype="multipart/form-data" id="uploadForm" class="upload-form">
                <div class="file-input-wrapper">
                    <input type="file" name="csv_file" id="csv_file" accept=".csv" required>
                </div>
                <button type="submit" class="btn btn-primary">Analyze Inventory</button>
                <button type="button" class="btn btn-secondary" onclick="loadDefault()">Load Default</button>
            </form>
            <div class="loading" id="loading">Processing inventory data... Please wait.</div>
        </div>
        
        {% if message %}
        <div class="message message-{{ message_type }}">{{ message }}</div>
        {% endif %}
        
        <div class="stats">
            <div class="stat-card">
                <h3>Total Products</h3>
                <div class="value">{{ total_products }}</div>
            </div>
            <div class="stat-card">
                <h3>Low Stock Items</h3>
                <div class="value">{{ low_stock_count }}</div>
            </div>
            <div class="stat-card">
                <h3>Items Needing Reorder</h3>
                <div class="value">{{ reorder_count }}</div>
            </div>
        </div>
        
        {% if low_stock_items %}
        <div class="section">
            <h2>⚠️ Low Stock Items (Requiring Immediate Attention)</h2>
            <table>
                <thead>
                    <tr>
                        <th>Product ID</th>
                        <th>Product Name</th>
                        <th>Current Stock</th>
                        <th>Reorder Level</th>
                        <th>Forecasted Demand</th>
                        <th>Days Remaining</th>
                        <th>Recommended Reorder</th>
                    </tr>
                </thead>
                <tbody>
                    {% for item in low_stock_items %}
                    <tr>
                        <td>{{ item.product_id }}</td>
                        <td><strong>{{ item.product_name }}</strong></td>
                        <td>{{ item.current_stock }}</td>
                        <td>{{ item.reorder_level }}</td>
                        <td>{{ item.forecasted_daily_demand }}</td>
                        <td>{{ item.days_remaining_at_forecast }}</td>
                        <td class="reorder-qty">{{ item.recommended_reorder_quantity }} units</td>
                    </tr>
                    {% endfor %}
                </tbody>
            </table>
        </div>
        {% endif %}
        
        <div class="section">
            <h2>📊 Complete Inventory Analysis</h2>
            {% if recommendations %}
            <table>
                <thead>
                    <tr>
                        <th>Product ID</th>
                        <th>Product Name</th>
                        <th>Current Stock</th>
                        <th>Reorder Level</th>
                        <th>Forecasted Demand</th>
                        <th>Status</th>
                        <th>Reorder Qty</th>
                    </tr>
                </thead>
                <tbody>
                    {% for item in recommendations %}
                    <tr>
                        <td>{{ item.product_id }}</td>
                        <td>{{ item.product_name }}</td>
                        <td>{{ item.current_stock }}</td>
                        <td>{{ item.reorder_level }}</td>
                        <td>{{ item.forecasted_daily_demand }}</td>
                        <td>
                            <span class="status-{{ item.stock_status.lower() }}">
                                {{ item.stock_status }}
                            </span>
                        </td>
                        <td class="reorder-qty">
                            {% if item.recommended_reorder_quantity > 0 %}
                                {{ item.recommended_reorder_quantity }} units
                            {% else %}
                                -
                            {% endif %}
                        </td>
                    </tr>
                    {% endfor %}
                </tbody>
            </table>
            {% else %}
            <div class="no-data">No inventory data available</div>
            {% endif %}
        </div>
    </div>
    
    <script>
        // Minimal JavaScript for form interaction
        document.getElementById('uploadForm').addEventListener('submit', function(e) {
            var fileInput = document.getElementById('csv_file');
            if (fileInput.files.length > 0) {
                document.getElementById('loading').style.display = 'block';
            }
        });
        
        function loadDefault() {
            window.location.href = '/';
        }
    </script>
</body>
</html>
"""


def run_inventory_analysis(inventory_data=None, inventory_file_path=None):
    """
    Reusable function to run inventory analysis.
    Can work with either direct inventory data or a file path.
    
    Args:
        inventory_data: Optional list of inventory dictionaries (from CSV upload)
        inventory_file_path: Optional path to compressed inventory file
    
    Returns:
        Dictionary with analysis results and status
    """
    try:
        # Initialize agent (file path is required for init, but we'll override if data provided)
        if inventory_file_path is None:
            base_path = Path(__file__).parent
            inventory_file_path = str(base_path / "data" / "compressed_inventory.zlib")
        
        agent = InventoryAgent(inventory_file_path, forecasting_method="moving_average")
        
        # If inventory data is provided directly (from upload), use it
        if inventory_data:
            agent.set_inventory_data(inventory_data)
        else:
            # Otherwise, load from file
            agent.load_inventory()
        
        if not agent.inventory_data:
            return {
                'status': 'error',
                'message': 'No inventory data available',
                'total_products': 0,
                'low_stock_count': 0,
                'reorder_count': 0,
                'low_stock_items': [],
                'recommendations': []
            }
        
        # Forecast demand
        agent.forecast_all_demand()
        
        # Generate recommendations
        agent.generate_reorder_recommendations(safety_stock_days=7)
        
        # Get low stock items
        low_stock_items = agent.get_low_stock_items()
        
        # Count items that need reordering
        reorder_count = sum(1 for rec in agent.reorder_recommendations 
                            if rec['recommended_reorder_quantity'] > 0)
        
        return {
            'status': 'success',
            'total_products': len(agent.inventory_data),
            'low_stock_count': len(low_stock_items),
            'reorder_count': reorder_count,
            'low_stock_items': low_stock_items,
            'recommendations': agent.reorder_recommendations
        }
    except Exception as e:
        return {
            'status': 'error',
            'message': f'Error processing inventory: {str(e)}',
            'total_products': 0,
            'low_stock_count': 0,
            'reorder_count': 0,
            'low_stock_items': [],
            'recommendations': []
        }


@app.route('/')
def index():
    """Main route that displays inventory analysis results from default file."""
    # Run analysis with default file
    results = run_inventory_analysis()
    
    # Prepare template variables
    template_vars = {
        'total_products': results.get('total_products', 0),
        'low_stock_count': results.get('low_stock_count', 0),
        'reorder_count': results.get('reorder_count', 0),
        'low_stock_items': results.get('low_stock_items', []),
        'recommendations': results.get('recommendations', []),
        'message': None,
        'message_type': None
    }
    
    # Add error message if any
    if results['status'] == 'error':
        template_vars['message'] = results.get('message', 'Error loading inventory data')
        template_vars['message_type'] = 'error'
    
    return render_template_string(HTML_TEMPLATE, **template_vars)


@app.route('/upload', methods=['POST'])
def upload_csv():
    """Handle CSV file upload and process inventory analysis."""
    if 'csv_file' not in request.files:
        return render_template_string(HTML_TEMPLATE,
                                     total_products=0,
                                     low_stock_count=0,
                                     reorder_count=0,
                                     low_stock_items=[],
                                     recommendations=[],
                                     message='No file selected',
                                     message_type='error')
    
    file = request.files['csv_file']
    
    # Check if file is selected
    if file.filename == '':
        return render_template_string(HTML_TEMPLATE,
                                     total_products=0,
                                     low_stock_count=0,
                                     reorder_count=0,
                                     low_stock_items=[],
                                     recommendations=[],
                                     message='No file selected',
                                     message_type='error')
    
    # Check if file is CSV
    if not file.filename.endswith('.csv'):
        return render_template_string(HTML_TEMPLATE,
                                     total_products=0,
                                     low_stock_count=0,
                                     reorder_count=0,
                                     low_stock_items=[],
                                     recommendations=[],
                                     message='Please upload a CSV file',
                                     message_type='error')
    
    try:
        # Read CSV content
        csv_content = file.read().decode('utf-8')
        
        # Validate CSV has required columns
        if 'product_id' not in csv_content or 'current_stock' not in csv_content:
            return render_template_string(HTML_TEMPLATE,
                                         total_products=0,
                                         low_stock_count=0,
                                         reorder_count=0,
                                         low_stock_items=[],
                                         recommendations=[],
                                         message='CSV must contain columns: product_id, product_name, current_stock, daily_sales, reorder_level',
                                         message_type='error')
        
        # Load inventory data from CSV
        inventory_data = load_inventory_from_csv_string(csv_content)
        
        if not inventory_data:
            return render_template_string(HTML_TEMPLATE,
                                         total_products=0,
                                         low_stock_count=0,
                                         reorder_count=0,
                                         low_stock_items=[],
                                         recommendations=[],
                                         message='No valid inventory data found in CSV',
                                         message_type='error')
        
        # Run analysis with uploaded data
        results = run_inventory_analysis(inventory_data=inventory_data)
        
        # Prepare template variables
        template_vars = {
            'total_products': results.get('total_products', 0),
            'low_stock_count': results.get('low_stock_count', 0),
            'reorder_count': results.get('reorder_count', 0),
            'low_stock_items': results.get('low_stock_items', []),
            'recommendations': results.get('recommendations', []),
            'message': f'Successfully processed {len(inventory_data)} products from uploaded CSV',
            'message_type': 'success'
        }
        
        # Add error message if any
        if results['status'] == 'error':
            template_vars['message'] = results.get('message', 'Error processing inventory data')
            template_vars['message_type'] = 'error'
        
        return render_template_string(HTML_TEMPLATE, **template_vars)
        
    except UnicodeDecodeError:
        return render_template_string(HTML_TEMPLATE,
                                     total_products=0,
                                     low_stock_count=0,
                                     reorder_count=0,
                                     low_stock_items=[],
                                     recommendations=[],
                                     message='Error reading file. Please ensure the CSV file is UTF-8 encoded.',
                                     message_type='error')
    except Exception as e:
        return render_template_string(HTML_TEMPLATE,
                                     total_products=0,
                                     low_stock_count=0,
                                     reorder_count=0,
                                     low_stock_items=[],
                                     recommendations=[],
                                     message=f'Error processing file: {str(e)}',
                                     message_type='error')


@app.route('/api/analysis')
def api_analysis():
    """API endpoint that returns inventory analysis as JSON."""
    base_path = Path(__file__).parent
    inventory_file = str(base_path / "data" / "compressed_inventory.zlib")
    
    agent = InventoryAgent(inventory_file, forecasting_method="moving_average")
    results = agent.run_full_analysis()
    
    return jsonify(results)


if __name__ == '__main__':
    print("Starting Inventory Management Agent Web Application...")
    print("Access the application at: http://127.0.0.1:5000")
    app.run(debug=True, host='127.0.0.1', port=5000)



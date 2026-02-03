"""
Inventory Management Agent.

This module implements the core inventory management agent that:
- Loads inventory data from compressed files
- Forecasts demand for each product
- Decides reorder quantities based on current stock, forecasted demand, and reorder levels
"""

from typing import List, Dict, Optional
from pathlib import Path
from agent.compression import load_inventory_from_zlib, load_inventory_from_csv_string
from agent.forecasting import forecast_demand


class InventoryAgent:
    """
    Main inventory management agent class.
    
    Handles inventory data loading, demand forecasting, and reorder decisions.
    """
    
    def __init__(self, inventory_file_path: str, forecasting_method: str = "moving_average"):
        """
        Initialize the inventory agent.
        
        Args:
            inventory_file_path: Path to the compressed inventory file
            forecasting_method: Method to use for demand forecasting
        """
        self.inventory_file_path = inventory_file_path
        self.forecasting_method = forecasting_method
        self.inventory_data: List[Dict] = []
        self.forecasts: Dict[str, float] = {}
        self.reorder_recommendations: List[Dict] = []
    
    def load_inventory(self) -> None:
        """Load inventory data from the compressed zlib file."""
        try:
            self.inventory_data = load_inventory_from_zlib(self.inventory_file_path)
            print(f"Loaded {len(self.inventory_data)} products from inventory.")
        except FileNotFoundError:
            print(f"Error: Inventory file not found at {self.inventory_file_path}")
            self.inventory_data = []
        except Exception as e:
            print(f"Error loading inventory: {str(e)}")
            self.inventory_data = []
    
    def set_inventory_data(self, inventory_data: List[Dict]) -> None:
        """
        Set inventory data directly (useful for uploaded CSV files).
        This allows processing inventory without requiring a zlib file.
        
        Args:
            inventory_data: List of dictionaries containing inventory data
        """
        self.inventory_data = inventory_data
        print(f"Set inventory data: {len(self.inventory_data)} products.")
    
    def forecast_all_demand(self) -> None:
        """Forecast demand for all products in the inventory."""
        self.forecasts = {}
        
        for product in self.inventory_data:
            product_id = product['product_id']
            forecasted_demand = forecast_demand(
                product, 
                method=self.forecasting_method
            )
            self.forecasts[product_id] = forecasted_demand
        
        print(f"Demand forecasted for {len(self.forecasts)} products.")
    
    def calculate_reorder_quantity(self, product: Dict, forecasted_demand: float, 
                                   safety_stock_days: int = 7) -> int:
        """
        Calculate recommended reorder quantity for a product.
        
        Args:
            product: Product data dictionary
            forecasted_demand: Forecasted daily demand
            safety_stock_days: Number of days of safety stock to maintain
        
        Returns:
            Recommended reorder quantity
        """
        current_stock = product['current_stock']
        reorder_level = product['reorder_level']
        
        # Calculate days of stock remaining at forecasted demand rate
        if forecasted_demand > 0:
            days_remaining = current_stock / forecasted_demand
        else:
            days_remaining = float('inf')
        
        # Calculate target stock level (reorder_level + safety stock)
        safety_stock = forecasted_demand * safety_stock_days
        target_stock = max(reorder_level, int(safety_stock))
        
        # Calculate reorder quantity
        if current_stock <= reorder_level:
            # Need to reorder to reach target stock
            reorder_qty = target_stock - current_stock
            # Add buffer for forecasted demand during lead time (assuming 3 days lead time)
            lead_time_demand = forecasted_demand * 3
            reorder_qty += int(lead_time_demand)
        else:
            reorder_qty = 0
        
        return max(0, reorder_qty)
    
    def generate_reorder_recommendations(self, safety_stock_days: int = 7) -> None:
        """
        Generate reorder recommendations for all products.
        
        Args:
            safety_stock_days: Number of days of safety stock to maintain
        """
        self.reorder_recommendations = []
        
        for product in self.inventory_data:
            product_id = product['product_id']
            forecasted_demand = self.forecasts.get(product_id, product['daily_sales'])
            
            reorder_qty = self.calculate_reorder_quantity(
                product, 
                forecasted_demand, 
                safety_stock_days
            )
            
            # Calculate stock status
            current_stock = product['current_stock']
            reorder_level = product['reorder_level']
            stock_status = "LOW" if current_stock <= reorder_level else "OK"
            
            recommendation = {
                'product_id': product_id,
                'product_name': product['product_name'],
                'current_stock': current_stock,
                'reorder_level': reorder_level,
                'forecasted_daily_demand': forecasted_demand,
                'stock_status': stock_status,
                'recommended_reorder_quantity': reorder_qty,
                'days_remaining_at_forecast': round(current_stock / forecasted_demand, 1) if forecasted_demand > 0 else float('inf')
            }
            
            self.reorder_recommendations.append(recommendation)
        
        print(f"Generated reorder recommendations for {len(self.reorder_recommendations)} products.")
    
    def get_low_stock_items(self) -> List[Dict]:
        """Get list of products with stock levels at or below reorder level."""
        return [
            rec for rec in self.reorder_recommendations 
            if rec['stock_status'] == 'LOW'
        ]
    
    def run_full_analysis(self, safety_stock_days: int = 7) -> Dict:
        """
        Run complete inventory analysis: load, forecast, and generate recommendations.
        
        Args:
            safety_stock_days: Number of days of safety stock to maintain
        
        Returns:
            Dictionary containing analysis results
        """
        # Load inventory data
        self.load_inventory()
        
        if not self.inventory_data:
            return {
                'status': 'error',
                'message': 'No inventory data loaded'
            }
        
        # Forecast demand
        self.forecast_all_demand()
        
        # Generate recommendations
        self.generate_reorder_recommendations(safety_stock_days)
        
        # Get low stock items
        low_stock_items = self.get_low_stock_items()
        
        return {
            'status': 'success',
            'total_products': len(self.inventory_data),
            'low_stock_count': len(low_stock_items),
            'recommendations': self.reorder_recommendations,
            'low_stock_items': low_stock_items
        }


if __name__ == "__main__":
    # Example usage
    base_path = Path(__file__).parent.parent
    inventory_file = str(base_path / "data" / "compressed_inventory.zlib")
    
    # Create and run agent
    agent = InventoryAgent(inventory_file, forecasting_method="moving_average")
    results = agent.run_full_analysis()
    
    if results['status'] == 'success':
        print(f"\n=== Inventory Analysis Results ===")
        print(f"Total Products: {results['total_products']}")
        print(f"Low Stock Items: {results['low_stock_count']}")
        print("\n=== Low Stock Items ===")
        for item in results['low_stock_items']:
            print(f"{item['product_name']} (ID: {item['product_id']}): "
                  f"Stock: {item['current_stock']}, "
                  f"Reorder Qty: {item['recommended_reorder_quantity']}")



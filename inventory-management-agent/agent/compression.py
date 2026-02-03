"""
Compression module for inventory data management.

This module provides functions to compress and decompress CSV inventory data
using Python's zlib library for efficient storage and transmission.
"""

import zlib
import csv
import io
from pathlib import Path
from typing import List, Dict


def compress_csv_to_zlib(csv_file_path: str, output_path: str) -> None:
    """
    Compress a CSV file to zlib format.
    
    Args:
        csv_file_path: Path to the input CSV file
        output_path: Path where the compressed file will be saved
    """
    # Read the CSV file content
    with open(csv_file_path, 'r', encoding='utf-8') as f:
        csv_content = f.read()
    
    # Compress the content using zlib
    compressed_data = zlib.compress(csv_content.encode('utf-8'), level=9)
    
    # Write compressed data to file
    with open(output_path, 'wb') as f:
        f.write(compressed_data)
    
    print(f"CSV file compressed successfully: {output_path}")


def decompress_zlib_to_csv(zlib_file_path: str, output_path: str = None) -> str:
    """
    Decompress a zlib file back to CSV format.
    
    Args:
        zlib_file_path: Path to the compressed zlib file
        output_path: Optional path to save the decompressed CSV file.
                     If None, returns the content as string.
    
    Returns:
        Decompressed CSV content as string
    """
    # Read compressed data
    with open(zlib_file_path, 'rb') as f:
        compressed_data = f.read()
    
    # Decompress the data
    decompressed_content = zlib.decompress(compressed_data).decode('utf-8')
    
    # Save to file if output path is provided
    if output_path:
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(decompressed_content)
        print(f"File decompressed successfully: {output_path}")
    
    return decompressed_content


def load_inventory_from_zlib(zlib_file_path: str) -> List[Dict]:
    """
    Load inventory data directly from a compressed zlib file.
    
    Args:
        zlib_file_path: Path to the compressed inventory file
    
    Returns:
        List of dictionaries containing inventory data
    """
    # Decompress the file
    csv_content = decompress_zlib_to_csv(zlib_file_path)
    
    # Parse CSV content
    csv_reader = csv.DictReader(io.StringIO(csv_content))
    inventory_data = list(csv_reader)
    
    # Convert numeric fields to appropriate types
    for item in inventory_data:
        item['current_stock'] = int(item['current_stock'])
        item['daily_sales'] = float(item['daily_sales'])
        item['reorder_level'] = int(item['reorder_level'])
    
    return inventory_data


def load_inventory_from_csv_string(csv_content: str) -> List[Dict]:
    """
    Load inventory data directly from CSV string content.
    Used for processing uploaded CSV files.
    
    Args:
        csv_content: CSV file content as string
    
    Returns:
        List of dictionaries containing inventory data
    """
    # Parse CSV content
    csv_reader = csv.DictReader(io.StringIO(csv_content))
    inventory_data = list(csv_reader)
    
    # Convert numeric fields to appropriate types
    for item in inventory_data:
        item['current_stock'] = int(item['current_stock'])
        item['daily_sales'] = float(item['daily_sales'])
        item['reorder_level'] = int(item['reorder_level'])
    
    return inventory_data


if __name__ == "__main__":
    # Example usage: compress the inventory CSV file
    base_path = Path(__file__).parent.parent
    csv_path = base_path / "data" / "inventory.csv"
    zlib_path = base_path / "data" / "compressed_inventory.zlib"
    
    if csv_path.exists():
        compress_csv_to_zlib(str(csv_path), str(zlib_path))
    else:
        print(f"Error: {csv_path} not found")



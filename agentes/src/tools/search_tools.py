
import sqlite3
from pathlib import Path
from typing import List, Dict, Any

# Path to the database file
DB_PATH = Path(__file__).parent.parent / "data" / "imoveis.db"

def search_properties_tool(query: str = None, limit: int = 20, bairro: str = None, min_price: float = None, max_price: float = None) -> List[Dict[str, Any]]:
    """
    Searches for properties in the database based on criteria.
    
    Args:
        query: Optional free text query (not fully implemented in SQLite, used for simple title match if provided)
        limit: Max number of results
        bairro: Filter by neighborhood
        min_price: Minimum price
        max_price: Maximum price
        
    Returns:
        List of property details as dictionaries.
    """
    try:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        sql = "SELECT * FROM Imovel WHERE 1=1"
        params = []
        
        if bairro:
            sql += " AND Bairro LIKE ?"
            params.append(f"%{bairro}%")
            
        if min_price:
            sql += " AND Preco >= ?"
            params.append(min_price)
            
        if max_price:
            sql += " AND Preco <= ?"
            params.append(max_price)
            
        if query:
            # Simple keyword search in title if query is provided and specific filters aren't enough
            sql += " AND (Titulo LIKE ? OR Descricao LIKE ?)"
            params.append(f"%{query}%")
            params.append(f"%{query}%")
            
        sql += " LIMIT ?"
        params.append(limit)
        
        cursor.execute(sql, params)
        rows = cursor.fetchall()
        
        results = []
        for row in rows:
            results.append(dict(row))
            
        conn.close()
        return results
        
    except Exception as e:
        return [{"error": f"Database error: {str(e)}"}]

def get_property_details_tool(property_id: int) -> Dict[str, Any]:
    """
    Gets detailed information for a specific property.
    """
    try:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM Imovel WHERE ID = ?", (property_id,))
        row = cursor.fetchone()
        
        conn.close()
        
        if row:
            return dict(row)
        else:
            return {"error": "Property not found"}
            
    except Exception as e:
        return {"error": f"Database error: {str(e)}"}

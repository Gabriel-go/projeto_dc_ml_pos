
import sqlite3
from pathlib import Path
from typing import List, Dict, Any

DB_PATH = Path(__file__).parent.parent / "data" / "imoveis.db"

def compare_properties_tool(property_ids: List[int]) -> Dict[str, Any]:
    """
    Compares two or more properties side-by-side.
    """
    try:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        placeholders = ','.join('?' for _ in property_ids)
        sql = f"SELECT * FROM Imovel WHERE ID IN ({placeholders})"
        
        cursor.execute(sql, property_ids)
        rows = cursor.fetchall()
        
        properties = [dict(row) for row in rows]
        conn.close()
        
        if not properties:
            return {"error": "Properties not found"}
            
        # Enrich with price per sqm
        for p in properties:
            p['price_per_sqm'] = p['Preco'] / p['Metragem'] if p['Metragem'] else 0
            
        # Find best value
        best_value = min(properties, key=lambda x: x['price_per_sqm'])
        
        return {
            "properties": properties,
            "comparison_summary": {
                "count": len(properties),
                "cheapest": min(properties, key=lambda x: x['Preco'])['ID'],
                "most_expensive": max(properties, key=lambda x: x['Preco'])['ID'],
                "best_value_sqm": best_value['ID']
            }
        }

    except Exception as e:
        return {"error": f"Comparison error: {str(e)}"}

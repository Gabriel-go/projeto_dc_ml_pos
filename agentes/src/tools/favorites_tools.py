
import sqlite3
from pathlib import Path
from typing import Dict, Any
from datetime import datetime

DB_PATH = Path(__file__).parent.parent / "data" / "imoveis.db"

def save_favorite_tool(property_id: int, notes: str = "") -> Dict[str, Any]:
    """
    Saves a property to favorites list with optional notes.
    
    Args:
        property_id: ID of the property to save
        notes: Optional personal notes about the property
        
    Returns:
        Dictionary with success status and message
    """
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        # Check if property exists
        cursor.execute('SELECT ID FROM Imovel WHERE ID = ?', (property_id,))
        if not cursor.fetchone():
            conn.close()
            return {"status": "error", "message": f"Property ID {property_id} not found"}
        
        # Try to insert into Favoritos
        try:
            cursor.execute('''
                INSERT INTO Favoritos (imovel_id, notas, adicionado_em) 
                VALUES (?, ?, ?)
            ''', (property_id, notes, datetime.now().isoformat()))
            conn.commit()
            conn.close()
            
            return {
                "status": "success",
                "message": f"Property {property_id} saved to favorites!",
                "property_id": property_id
            }
            
        except sqlite3.IntegrityError:
            conn.close()
            return {
                "status": "error",
                "message": "Property already in favorites"
            }
            
    except Exception as e:
        return {"status": "error", "message": f"Database error: {str(e)}"}


def list_favorites_tool() -> Dict[str, Any]:
    """
    Lists all favorite properties with their details.
    
    Returns:
        Dictionary with list of favorite properties
    """
    try:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT 
                f.id as favorite_id,
                f.imovel_id,
                i.Titulo,
                i.Preco,
                i.Bairro,
                i.Metragem,
                i.Quartos,
                f.notas,
                f.adicionado_em
            FROM Favoritos f
            JOIN Imovel i ON f.imovel_id = i.ID
            ORDER BY f.adicionado_em DESC
        ''')
        
        rows = cursor.fetchall()
        conn.close()
        
        if not rows:
            return {
                "status": "success",
                "message": "No favorites saved yet",
                "favorites": []
            }
        
        favorites = []
        for row in rows:
            favorites.append({
                "favorite_id": row['favorite_id'],
                "property_id": row['imovel_id'],
                "title": row['Titulo'],
                "price": row['Preco'],
                "neighborhood": row['Bairro'],
                "area": row['Metragem'],
                "rooms": row['Quartos'],
                "notes": row['notas'],
                "added_at": row['adicionado_em']
            })
        
        return {
            "status": "success",
            "message": f"Found {len(favorites)} favorite(s)",
            "count": len(favorites),
            "favorites": favorites
        }
        
    except Exception as e:
        return {"status": "error", "message": f"Database error: {str(e)}"}


def remove_favorite_tool(property_id: int) -> Dict[str, Any]:
    """
    Removes a property from favorites list.
    
    Args:
        property_id: ID of the property to remove
        
    Returns:
        Dictionary with success status and message
    """
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute('DELETE FROM Favoritos WHERE imovel_id = ?', (property_id,))
        
        if cursor.rowcount == 0:
            conn.close()
            return {
                "status": "error",
                "message": f"Property {property_id} not in favorites"
            }
        
        conn.commit()
        conn.close()
        
        return {
            "status": "success",
            "message": f"Property {property_id} removed from favorites"
        }
        
    except Exception as e:
        return {"status": "error", "message": f"Database error: {str(e)}"}


import sqlite3
from pathlib import Path
from typing import Dict, Any

DB_PATH = Path(__file__).parent.parent / "data" / "imoveis.db"

def calculate_risk_tool(property_id: int) -> Dict[str, Any]:
    """
    Calculates investment risk for a property.
    Returns a score from 0 (Safe) to 100 (High Risk).
    """
    try:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        # Get property details
        cursor.execute("SELECT * FROM Imovel WHERE ID = ?", (property_id,))
        prop = cursor.fetchone()
        
        if not prop:
            conn.close()
            return {"error": "Property not found"}
            
        prop_dict = dict(prop)
        
        # Get neighborhood stats for comparison
        bairro = prop_dict.get('Bairro')
        cursor.execute("SELECT AVG(Preco) as avg_price, AVG(Metragem) as avg_area FROM Imovel WHERE Bairro = ?", (bairro,))
        stats = cursor.fetchone()
        
        conn.close()
        
        risk_score = 50 # Start at medium
        factors = []
        
        if stats and stats['avg_price']:
            avg_price_sqm = stats['avg_price'] / stats['avg_area'] if stats['avg_area'] else 0
            prop_price_sqm = prop_dict['Preco'] / prop_dict['Metragem'] if prop_dict['Metragem'] else 0
            
            if avg_price_sqm > 0:
                deviation = (prop_price_sqm - avg_price_sqm) / avg_price_sqm
                
                if deviation > 0.2:
                    risk_score += 20
                    factors.append("Preço por m² muito acima da média da região (+20 risco)")
                elif deviation < -0.2:
                    risk_score -= 10
                    factors.append("Preço por m² abaixo da média da região (-10 risco)")
                    
        # Basic heuristic checks
        if prop_dict.get('Vagas', 0) == 0:
            risk_score += 10
            factors.append("Sem vaga de garagem (+10 risco)")
            
        # Save to database for historical tracking
        try:
            save_conn = sqlite3.connect(DB_PATH)
            cursor = save_conn.cursor()
            
            risk_level = "Alto" if risk_score > 70 else "Médio" if risk_score > 30 else "Baixo"
            factors_text = "\n".join(factors) if factors else "Nenhum fator de risco significativo"
            
            cursor.execute('''
                INSERT INTO AnaliseRisco (imovel_id, score_risco, level_risco, fatores)
                VALUES (?, ?, ?, ?)
            ''', (property_id, min(max(risk_score, 0), 100), risk_level, factors_text))
            
            save_conn.commit()
            save_conn.close()
        except Exception as db_error:
            # Don't fail if DB save fails, just log it
            factors.append(f"Warning: Could not save to database: {str(db_error)}")
            
        return {
            "property_id": property_id,
            "risk_score": min(max(risk_score, 0), 100),
            "risk_level": "Alto" if risk_score > 70 else "Médio" if risk_score > 30 else "Baixo",
            "factors": factors
        }

    except Exception as e:
        return {"error": f"Analysis error: {str(e)}"}

def get_market_stats_tool(bairro: str = None) -> Dict[str, Any]:
    """
    Returns market statistics for a given neighborhood or全市.
    Enhanced with top neighborhoods and area metrics.
    """
    try:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        # Main statistics query
        query = '''
            SELECT 
                COUNT(*) as total_imoveis,
                AVG(Preco) as preco_medio,
                MIN(Preco) as preco_min,
                MAX(Preco) as preco_max,
                AVG(Metragem) as metragem_media,
                AVG(CASE WHEN Metragem > 0 THEN Preco / Metragem ELSE 0 END) as preco_m2_medio
            FROM Imovel 
            WHERE 1=1
        '''
        params = []
        
        if bairro:
            query += " AND Bairro LIKE ?"
            params.append(f"%{bairro}%")
        
        cursor.execute(query, params)
        row = cursor.fetchone()
        
        result = {
            "status": "success",
            "bairro_filter": bairro if bairro else "Todos",
            "total_imoveis": row['total_imoveis'],
            "preco_medio": round(row['preco_medio'], 2) if row['preco_medio'] else 0,
            "preco_min": row['preco_min'],
            "preco_max": row['preco_max'],
            "metragem_media": round(row['metragem_media'], 2) if row['metragem_media'] else 0,
            "preco_m2_medio": round(row['preco_m2_medio'], 2) if row['preco_m2_medio'] else 0
        }
        
        # Get top 3 neighborhoods (only if not filtering by specific neighborhood)
        if not bairro:
            cursor.execute('''
                SELECT Bairro, COUNT(*) as quantidade
                FROM Imovel
                WHERE Bairro IS NOT NULL AND Bairro != ''
                GROUP BY Bairro
                ORDER BY quantidade DESC
                LIMIT 3
            ''')
            top_bairros = cursor.fetchall()
            result["top_bairros"] = [
                {"bairro": row['Bairro'], "quantidade": row['quantidade']}
                for row in top_bairros
            ]
        
        conn.close()
        
        if result['total_imoveis'] == 0:
            return {"status": "success", "message": "No data found for this neighborhood"}
            
        return result
            
    except Exception as e:
        return {"error": f"Database error: {str(e)}"}

def calculate_roi_tool(
    purchase_price: float,
    monthly_rent: float,
    annual_appreciation_rate: float = 5.0,
    years: int = 10
) -> Dict[str, Any]:
    """
    Calculates ROI (Return on Investment) for a property investment.
    
    Args:
        purchase_price: Property purchase price in R$
        monthly_rent: Estimated monthly rent in R$
        annual_appreciation_rate: Expected annual appreciation rate (%)
        years: Investment period in years
        
    Returns:
        Dictionary with ROI analysis including rental income, appreciation, and total ROI
    """
    try:
        # Rental income calculations
        annual_rent = monthly_rent * 12
        total_rental_income = annual_rent * years
        
        # Annual yield (rental return)
        annual_yield = (annual_rent / purchase_price) * 100
        
        # Property appreciation
        future_value = purchase_price * ((1 + annual_appreciation_rate/100) ** years)
        capital_gain = future_value - purchase_price
        
        # Total ROI
        total_return = total_rental_income + capital_gain
        total_roi = (total_return / purchase_price) * 100
        annualized_roi = total_roi / years
        
        return {
            "status": "success",
            "investment": {
                "purchase_price": purchase_price,
                "monthly_rent": monthly_rent,
                "years": years
            },
            "rental_income": {
                "annual": annual_rent,
                "total": total_rental_income,
                "annual_yield_percent": round(annual_yield, 2)
            },
            "appreciation": {
                "rate_percent": annual_appreciation_rate,
                "future_value": round(future_value, 2),
                "capital_gain": round(capital_gain, 2)
            },
            "roi": {
                "total_percent": round(total_roi, 2),
                "annualized_percent": round(annualized_roi, 2),
                "total_return": round(total_return, 2)
            }
        }
        
    except Exception as e:
        return {"error": f"ROI calculation error: {str(e)}"}

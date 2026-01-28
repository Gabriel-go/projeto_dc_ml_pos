
import requests
from typing import Dict, Any

def get_location_info_tool(cep: str) -> Dict[str, Any]:
    """
    Retrieves location information using ViaCEP API.
    
    Args:
        cep: Brazilian postal code (CEP) without formatting (e.g., "74000000")
        
    Returns:
        Dictionary with address information including street, neighborhood, city, and state
    """
    try:
        # Clean CEP (remove any formatting)
        cep_clean = cep.replace("-", "").replace(".", "").strip()
        
        # Validate CEP format (8 digits)
        if not cep_clean.isdigit() or len(cep_clean) != 8:
            return {
                "status": "error",
                "message": "Invalid CEP format. Must be 8 digits."
            }
        
        # Call ViaCEP API
        url = f"https://viacep.com.br/ws/{cep_clean}/json/"
        response = requests.get(url, timeout=5)
        
        if response.status_code == 200:
            data = response.json()
            
            # Check if CEP was not found
            if "erro" in data and data["erro"]:
                return {
                    "status": "error",
                    "message": "CEP not found"
                }
            
            return {
                "status": "success",
                "location": {
                    "cep": data.get('cep', ''),
                    "street": data.get('logradouro', 'N/A'),
                    "complement": data.get('complemento', ''),
                    "neighborhood": data.get('bairro', 'N/A'),
                    "city": data.get('localidade', 'N/A'),
                    "state": data.get('uf', 'N/A'),
                    "ibge_code": data.get('ibge', ''),
                    "gia_code": data.get('gia', ''),
                    "ddd": data.get('ddd', '')
                }
            }
        else:
            return {
                "status": "error",
                "message": f"ViaCEP API error: HTTP {response.status_code}"
            }
            
    except requests.Timeout:
        return {
            "status": "error",
            "message": "Request timeout. ViaCEP API is not responding."
        }
    except requests.RequestException as e:
        return {
            "status": "error",
            "message": f"Network error: {str(e)}"
        }
    except Exception as e:
        return {
            "status": "error",
            "message": f"Unexpected error: {str(e)}"
        }

"""
Test suite for all migrated tools
"""
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from tools.favorites_tools import save_favorite_tool, list_favorites_tool, remove_favorite_tool
from tools.analysis_tools import calculate_risk_tool, get_market_stats_tool, calculate_roi_tool
from tools.audit_tools import log_audit_tool, get_audit_logs_tool
from tools.location_tools import get_location_info_tool
from tools.search_tools import search_properties_tool, get_property_details_tool
from tools.comparison_tools import compare_properties_tool
from tools.ml_tools import predict_property_price

def test_favorites():
    """Test favorites system"""
    print("=" * 60)
    print("TESTANDO SISTEMA DE FAVORITOS")
    print("=" * 60)
    
    # Test save
    print("\n1. Salvando favorito...")
    result = save_favorite_tool(1, "Imóvel interessante para investimento")
    print(f"   Status: {result.get('status')}")
    print(f"   Message: {result.get('message')}")
    
    # Test list
    print("\n2. Listando favoritos...")
    result = list_favorites_tool()
    print(f"   Status: {result.get('status')}")
    print(f"   Total: {result.get('count', 0)} favoritos")
    if result.get('favorites'):
        print(f"   Primeiro: {result['favorites'][0].get('title', '')[:50]}")
    
    # Test remove (commenting out to avoid deleting)
    # print("\n3. Removendo favorito...")
    # result = remove_favorite_tool(1)
    # print(f"   Status: {result.get('status')}")


def test_roi():
    """Test ROI calculation"""
    print("\n" + "=" * 60)
    print("TESTANDO CÁLCULO DE ROI")
    print("=" * 60)
    
    result = calculate_roi_tool(
        purchase_price=500000,
        monthly_rent=2500,
        annual_appreciation_rate=5.0,
        years=10
    )
    
    print(f"\nStatus: {result.get('status')}")
    if result.get('status') == 'success':
        print(f"ROI Total: {result['roi']['total_percent']}%")
        print(f"ROI Anualizado: {result['roi']['annualized_percent']}%")
        print(f"Yield Anual: {result['rental_income']['annual_yield_percent']}%")
        print(f"Ganho de Capital: R$ {result['appreciation']['capital_gain']:,.2f}")


def test_audit():
    """Test audit logging"""
    print("\n" + "=" * 60)
    print("TESTANDO SISTEMA DE AUDITORIA")
    print("=" * 60)
    
    # Test log
    print("\n1. Registrando log de auditoria...")
    result = log_audit_tool(
        agent_name="TestAgent",
        user_query="buscar imóveis",
        tool_used="search_properties_tool",
        result_status="success",
        execution_time=150
    )
    print(f"   Status: {result.get('status')}")
    print(f"   Log ID: {result.get('log_id')}")
    
    # Test get logs
    print("\n2. Recuperando logs...")
    result = get_audit_logs_tool(limit=5)
    print(f"   Status: {result.get('status')}")
    print(f"   Total logs: {result.get('count', 0)}")


def test_location():
    """Test location API"""
    print("\n" + "=" * 60)
    print("TESTANDO CONSULTA DE CEP")
    print("=" * 60)
    
    result = get_location_info_tool("74000000")  # CEP de Goiânia
    print(f"\nStatus: {result.get('status')}")
    if result.get('status') == 'success':
        loc = result['location']
        print(f"CEP: {loc['cep']}")
        print(f"Bairro: {loc['neighborhood']}")
        print(f"Cidade: {loc['city']}")
        print(f"Estado: {loc['state']}")


def test_risk_analysis():
    """Test risk analysis with persistence"""
    print("\n" + "=" * 60)
    print("TESTANDO ANÁLISE DE RISCO (com persistência)")
    print("=" * 60)
    
    result = calculate_risk_tool(1)
    print(f"\nStatus: success" if 'property_id' in result else "error")
    if 'property_id' in result:
        print(f"Score de Risco: {result['risk_score']}/100")
        print(f"Nível: {result['risk_level']}")
        print(f"Fatores: {len(result.get('factors', []))} identificados")


def test_market_stats():
    """Test enhanced market statistics"""
    print("\n" + "=" * 60)
    print("TESTANDO ESTATÍSTICAS DE MERCADO (enriquecidas)")
    print("=" * 60)
    
    result = get_market_stats_tool()
    print(f"\nStatus: {result.get('status')}")
    if result.get('status') == 'success':
        print(f"Total de imóveis: {result.get('total_imoveis')}")
        print(f"Preço médio: R$ {result.get('preco_medio'):,.2f}")
        print(f"Metragem média: {result.get('metragem_media')} m²")
        print(f"Preço/m² médio: R$ {result.get('preco_m2_medio'):,.2f}")
        
        if result.get('top_bairros'):
            print("\nTop 3 Bairros:")
            for idx, b in enumerate(result['top_bairros'], 1):
                print(f"  {idx}. {b['bairro']}: {b['quantidade']} imóveis")


def test_search():
    """Test search functionality"""
    print("\n" + "=" * 60)
    print("TESTANDO BUSCA DE IMÓVEIS")
    print("=" * 60)
    
    result = search_properties_tool(limit=3)
    print(f"\nResultados: {len(result)} imóveis")
    if result and not result[0].get('error'):
        print(f"Primeiro: {result[0].get('Titulo', '')[:50]}")


def test_ml_prediction():
    """Test ML prediction"""
    print("\n" + "=" * 60)
    print("TESTANDO PREDIÇÃO ML")
    print("=" * 60)
    
    result = predict_property_price(
        metragem=100,
        quartos=3,
        banheiros=2,
        vagas=2,
        bairro="Setor Bueno",
        tipo_imovel="Apartamento"
    )
    
    if isinstance(result, (int, float)):
        print(f"\nPreço estimado: R$ {result:,.2f}")
    else:
        print(f"\nResultado: {result}")


if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("INICIANDO TESTES DAS FERRAMENTAS MIGRADAS")
    print("=" * 60)
    
    try:
        test_favorites()
        test_roi()
        test_audit()
        test_location()
        test_risk_analysis()
        test_market_stats()
        test_search()
        test_ml_prediction()
        
        print("\n" + "=" * 60)
        print("✅ TODOS OS TESTES CONCLUÍDOS")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n❌ ERRO NOS TESTES: {str(e)}")
        import traceback
        traceback.print_exc()

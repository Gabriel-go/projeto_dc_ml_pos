try:
    import pandas as pd
    import numpy as np
    from pycaret.regression import load_model, predict_model
    MISSING_DEPS = False
except ImportError:
    MISSING_DEPS = True
    print("--- ML Tool: Dependencies (pandas, pycaret) not found. ML features disabled. ---")

import os
from pathlib import Path

# Define the absolute path to the model
MODEL_PATH = Path(__file__).parent.parent / "ML" / "pipeline_precificacao_pycaret"
modelo_final = None

if not MISSING_DEPS:
    try:
        print(f"--- ML Tool: Loading model from {MODEL_PATH} ... ---")
        if MODEL_PATH.exists() or Path(str(MODEL_PATH) + ".pkl").exists(): 
             modelo_final = load_model(MODEL_PATH)
             print("--- ML Tool: Model loaded successfully. ---")
        else:
             print(f"--- ML Tool: Model file not found at {MODEL_PATH} ---")
    except Exception as e:
        print(f"--- ML Tool: Error loading model: {e} ---")

def predict_property_price(
    metragem: float, 
    quartos: int, 
    banheiros: int, 
    vagas: int, 
    bairro: str, 
    tipo_imovel: str
) -> float:
    """
    Predicts the market value of a property using a trained Machine Learning model.
    """
    if MISSING_DEPS:
         return "Error: ML dependencies (pandas, pycaret) not installed."
         
    if modelo_final is None:
        return "Error: ML Model not loaded."

    print(f"--- ML Tool: Predicting for {tipo_imovel} in {bairro} ({metragem}m2) ---")

    # Create DataFrame for input
    dados_entrada = pd.DataFrame([{
        'Metragem_Clean': metragem,
        'Quartos_Clean': quartos,
        'Banheiros_Clean': banheiros,
        'Vagas_Clean': vagas,
        'Bairro': bairro,
        'Tipo_Imovel': tipo_imovel
    }])

    try:
        # Predict (result is log scale based on the pipeline description)
        predicao_log = predict_model(modelo_final, data=dados_entrada)
        
        # Check column name, usually 'prediction_label' in PyCaret regression
        if 'prediction_label' in predicao_log.columns:
            valor_log = predicao_log['prediction_label'].iloc[0]
            
            # Convert from Log to Real value (np.expm1)
            valor_real = np.expm1(valor_log)
            print(f"--- ML Tool: Prediction successful: R$ {valor_real:,.2f} ---")
            return valor_real
        else:
             return "Error: Prediction column not found in model output."
             
    except Exception as e:
        print(f"--- ML Tool: Prediction error: {e} ---")
        return f"Error during prediction: {str(e)}"

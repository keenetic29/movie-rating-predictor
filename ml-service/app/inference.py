import torch
import joblib
import numpy as np
import pandas as pd
from pathlib import Path
import sys
import json
import warnings
warnings.filterwarnings('ignore')

from app.config import PREPROCESSORS_DIR, MODELS_DIR, DEVICE
from app.preprocessor import ImprovedDataPreprocessor
from app.preprocessor import DatasetStats, DeepNeuralNetwork

# Глобальные объекты
preprocessor = None
models = {}
meta_model = None
dnn_model = None
y_scaler = None

def load_artifacts():
    global preprocessor, models, meta_model, dnn_model, y_scaler
    
    print("Loading preprocessor...")
    preprocessor = ImprovedDataPreprocessor(str(PREPROCESSORS_DIR.parent))  # save_path нужен только для загрузки
    preprocessor.load_preprocessors()
    
    print("Loading base models...")
    # CatBoost
    from catboost import CatBoostRegressor
    models['catboost'] = CatBoostRegressor()
    models['catboost'].load_model(str(MODELS_DIR / "catboost.cbm"))
    
    # XGBoost
    import xgboost as xgb
    models['xgboost'] = xgb.XGBRegressor()
    models['xgboost'].load_model(str(MODELS_DIR / "xgboost.json"))
    
    # LightGBM
    import lightgbm as lgb
    models['lightgbm'] = joblib.load(str(MODELS_DIR / "lightgbm.pkl"))
    
    # DNN
    from app.preprocessor import DeepNeuralNetwork  # нужно импортировать класс из preprocessor
    dnn_state = torch.load(str(MODELS_DIR / "dnn.pt"), map_location=torch.device('cpu'))

    input_dim = 1349
    dnn_model = DeepNeuralNetwork(input_dim=input_dim)
    dnn_model.load_state_dict(dnn_state)
    dnn_model.to(DEVICE)
    dnn_model.eval()
    
    # y_scaler
    y_scaler = joblib.load(str(MODELS_DIR / "y_scaler.pkl"))
    
    print("Loading meta model...")
    from sklearn.ensemble import RandomForestRegressor
    meta_model = joblib.load(str(MODELS_DIR / "meta_model.pkl"))
    
    print("All artifacts loaded successfully!")

def predict(movie_data: dict) -> float:
    # Преобразуем в DataFrame
    df = pd.DataFrame([movie_data])
    
    # Предобработка (fit=False)
    df_clean = preprocessor._clean_data_inference(df)
    
    # Подготовка признаков (use_bert=True, как в обучении)
    X, _ = preprocessor.prepare_features(df_clean, fit=False, use_bert=True)
    
    # Получить предсказания базовых моделей
    preds = []
    preds.append(models['catboost'].predict(X))
    preds.append(models['xgboost'].predict(X))
    preds.append(models['lightgbm'].predict(X))
    
    # DNN
    import torch
    X_tensor = torch.FloatTensor(X.values).to(DEVICE)
    with torch.no_grad():
        dnn_pred_scaled = dnn_model(X_tensor).cpu().numpy().reshape(-1, 1)
        dnn_pred = y_scaler.inverse_transform(dnn_pred_scaled).flatten()
    preds.append(dnn_pred)
    
    base_preds = np.column_stack(preds)
    final_pred = meta_model.predict(base_preds)[0]
    return round(final_pred, 1)
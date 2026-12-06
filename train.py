import os
import joblib
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score,
    f1_score, mean_absolute_error, r2_score, confusion_matrix
)

os.makedirs('models', exist_ok=True)
df = pd.read_csv('data/dataset_gridload_nacional_AB.csv')

features = [
    'Hora_num', 'Dia_Semana', 'Es_Fin_Semana', 'Mes',
    'Temp_C', 'Humedad_pct', 'Sensacion_Termica_C',
    'Demanda_1h_antes', 'Demanda_24h_antes'
]

modelos_regionales = {}

for area, grupo in df.groupby('Area'):
    grupo = grupo.sort_values(['Fecha', 'Hora_num']).reset_index(drop=True)
    X = grupo[features]
    y_class = grupo['Etiqueta_Sobrecarga']
    y_reg = grupo['Demanda_MWh']
    
    X_train, X_test, yc_train, yc_test, yr_train, yr_test = train_test_split(
        X, y_class, y_reg, test_size=0.2, shuffle=False
    )
    
    # Random Forest optimizado en memoria (<15 MB comprimido para GitHub y Render Free Tier)
    clf = RandomForestClassifier(
        n_estimators=100, max_depth=14, min_samples_leaf=2, random_state=42, n_jobs=-1
    )
    clf.fit(X_train, yc_train)
    yc_pred = clf.predict(X_test)
    
    # Modelo base de referencia lineal
    logreg = make_pipeline(StandardScaler(), LogisticRegression(max_iter=500))
    logreg.fit(X_train, yc_train)
    yc_pred_lr = logreg.predict(X_test)
    
    # Regresor MWh optimizado
    reg = RandomForestRegressor(
        n_estimators=100, max_depth=14, min_samples_leaf=2, random_state=42, n_jobs=-1
    )
    reg.fit(X_train, yr_train)
    yr_pred = reg.predict(X_test)
    
    modelos_regionales[area] = {
        'nombre': grupo['Region_Nombre'].iloc[0],
        'clf': clf,
        'reg': reg,
        'umbral': float(grupo['Umbral_Region_MWh'].iloc[0]),
        'temp_media': float(grupo['Temp_C'].mean()),
        'registros': len(grupo),
        'accuracy_rf': float(accuracy_score(yc_test, yc_pred)),
        'accuracy_lr': float(accuracy_score(yc_test, yc_pred_lr)),
        'precision_B': float(precision_score(yc_test, yc_pred, zero_division=0)),
        'recall_B': float(recall_score(yc_test, yc_pred, zero_division=0)),
        'f1_B': float(f1_score(yc_test, yc_pred, zero_division=0)),
        'mae_mwh': float(mean_absolute_error(yr_test, yr_pred)),
        'r2_score': float(r2_score(yr_test, yr_pred)),
        'matriz_confusion': confusion_matrix(yc_test, yc_pred).tolist(),
        'importancias': dict(zip(features, clf.feature_importances_.round(4).tolist()))
    }
    print(f"[{area}] Accuracy RF: {modelos_regionales[area]['accuracy_rf']*100:.2f}% | R2: {modelos_regionales[area]['r2_score']:.4f}")

joblib.dump(
    {
        'features': features,
        'rango': f"{df['Fecha'].min()} a {df['Fecha'].max()}",
        'regiones': modelos_regionales
    },
    'models/gridload_nacional.joblib',
    compress=3
)

peso_mb = os.path.getsize('models/gridload_nacional.joblib') / (1024 * 1024)
print(f"\nModelo comprimido guardado: models/gridload_nacional.joblib ({peso_mb:.2f} MB)")
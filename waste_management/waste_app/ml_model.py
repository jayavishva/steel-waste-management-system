import numpy as np
import pandas as pd
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report
import os

# ── Load Dataset ──────────────────────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(BASE_DIR, 'data', 'steel_waste_management_1000_rows.csv')

df = pd.read_csv(CSV_PATH)

# ── Label Encoders ────────────────────────────────────────────────────────────
le_material  = LabelEncoder()
le_process   = LabelEncoder()
le_wastetype = LabelEncoder()
le_target    = LabelEncoder()

df['raw_material_enc']       = le_material.fit_transform(df['raw_material'])
df['production_process_enc'] = le_process.fit_transform(df['production_process'])
df['waste_type_enc']         = le_wastetype.fit_transform(df['waste_type'])

# ── Features & Target ─────────────────────────────────────────────────────────
FEATURES = [
    'raw_material_enc',
    'production_process_enc',
    'material_quantity_kg',
    'temperature_c',
    'production_time_hr',
    'waste_quantity_kg',
    'hazardous',
    'recyclable',
    'waste_type_enc',
]

X = df[FEATURES].values
y = le_target.fit_transform(df['management_strategy'])

# ── Train / Test Split ────────────────────────────────────────────────────────
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# ── Train LDA Model ───────────────────────────────────────────────────────────
lda = LinearDiscriminantAnalysis()
lda.fit(X_train, y_train)

y_pred   = lda.predict(X_test)
ACCURACY = round(accuracy_score(y_test, y_pred) * 100, 2)
REPORT   = classification_report(
    y_test, y_pred,
    target_names=le_target.classes_,
    output_dict=True
)

# ── Dataset Stats (for dashboard) ────────────────────────────────────────────
STRATEGY_DIST  = df['management_strategy'].value_counts().to_dict()
WASTETYPE_DIST = df['waste_type'].value_counts().to_dict()
MATERIAL_DIST  = df['raw_material'].value_counts().to_dict()
PROCESS_DIST   = df['production_process'].value_counts().to_dict()
TOTAL_RECORDS  = len(df)

# ── Strategy Details ──────────────────────────────────────────────────────────
STRATEGY_META = {
    'REDUCE': {
        'icon': '📉',
        'color': '#1565c0',
        'bg': '#e3f2fd',
        'description': 'Minimize waste generation at the source.',
        'action': (
            'Optimize raw material usage, production parameters, and '
            'energy consumption to reduce total waste output at this stage.'
        ),
    },
    'RECYCLE': {
        'icon': '♻️',
        'color': '#2e7d32',
        'bg': '#e8f5e9',
        'description': 'Process waste into reusable raw materials.',
        'action': (
            'Collect, sort, and send waste to a certified recycling '
            'facility. Material can be reprocessed and reintroduced as '
            'secondary raw material for related industries.'
        ),
    },
    'REUSE': {
        'icon': '🔄',
        'color': '#e65100',
        'bg': '#fff3e0',
        'description': 'Directly reuse waste in the production cycle.',
        'action': (
            'Clean and store the waste material for direct reuse in '
            'the next production cycle, reducing raw material costs '
            'and minimizing environmental impact.'
        ),
    },
    'TREATMENT': {
        'icon': '⚠️',
        'color': '#b71c1c',
        'bg': '#ffebee',
        'description': 'Hazardous waste — requires certified treatment.',
        'action': (
            'Isolate immediately. Label as hazardous. Notify the '
            'environmental safety officer and dispatch to a certified '
            'hazardous waste treatment facility without delay.'
        ),
    },
}

# ── Prediction Function ───────────────────────────────────────────────────────
def predict_strategy(raw_material, production_process, material_quantity_kg,
                     temperature_c, production_time_hr, waste_type,
                     waste_quantity_kg, hazardous, recyclable):

    rm_enc = le_material.transform([raw_material])[0]
    pp_enc = le_process.transform([production_process])[0]
    wt_enc = le_wastetype.transform([waste_type])[0]

    features = np.array([[
        rm_enc, pp_enc,
        float(material_quantity_kg),
        float(temperature_c),
        float(production_time_hr),
        float(waste_quantity_kg),
        int(hazardous),
        int(recyclable),
        wt_enc,
    ]])

    pred_encoded = lda.predict(features)[0]
    proba        = lda.predict_proba(features)[0]
    strategy     = le_target.inverse_transform([pred_encoded])[0]
    confidence   = round(float(np.max(proba)) * 100, 1)
    meta         = STRATEGY_META.get(strategy, {})

    return strategy, meta, confidence

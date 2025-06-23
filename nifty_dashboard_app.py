
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.model_selection import train_test_split
import seaborn as sns

# Load data
@st.cache_data
def load_data():
    df = pd.read_csv("nifty_sentiment_technical_vix.csv")
    return df.dropna()

df = load_data()

# Features and target
features = ['Sentiment Score', 'Volatility_3D', 'Volatility_5D', 'Volume_Norm',
            'RSI_14', 'MACD', 'MACD_Signal', 'SMA_20', 'SMA_50', 'MA_Crossover', 'VIX']
target = 'Target'

X = df[features]
y = df[target]

# Split data
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, shuffle=False)

# Train model
model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X_train, y_train)
y_pred = model.predict(X_test)

# Display metrics
st.title("NIFTY 50 Movement Prediction Dashboard")
st.subheader("Model Evaluation")
st.text("Classification Report:")
st.text(classification_report(y_test, y_pred))

# Confusion Matrix
st.subheader("Confusion Matrix")
cm = confusion_matrix(y_test, y_pred)
fig, ax = plt.subplots()
sns.heatmap(cm, annot=True, fmt="d", cmap="Blues", xticklabels=["Down", "Up"], yticklabels=["Down", "Up"])
plt.xlabel("Predicted")
plt.ylabel("Actual")
st.pyplot(fig)

# Feature Importances
st.subheader("Feature Importance")
importances = pd.Series(model.feature_importances_, index=features).sort_values(ascending=True)
fig2, ax2 = plt.subplots()
importances.plot(kind="barh", ax=ax2)
plt.title("Random Forest Feature Importances")
st.pyplot(fig2)

# Optional: Allow prediction for a single input
st.subheader("Try Manual Prediction")
input_data = {feature: st.number_input(feature, value=float(X.mean()[feature])) for feature in features}
if st.button("Predict Movement"):
    input_df = pd.DataFrame([input_data])
    prediction = model.predict(input_df)[0]
    st.success("Predicted Movement: 📈 Up" if prediction == 1 else "📉 Down")


from pathlib import Path
import numpy as np
import librosa
import joblib

from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    accuracy_score,
    balanced_accuracy_score
)

# Dataset folders
BASE = Path("audio_ai/datasets/ADIMA_Kannada")
OUTPUT = Path("audio_ai/outputs")
OUTPUT.mkdir(parents=True, exist_ok=True)

# Extract MFCC features from one audio file
def extract_features(file_path):
    audio, sr = librosa.load(
        file_path,
        sr=16000,
        mono=True
    )

    mfcc = librosa.feature.mfcc(
        y=audio,
        sr=sr,
        n_mfcc=13
    )

    features = np.concatenate([
        np.mean(mfcc, axis=1),
        np.std(mfcc, axis=1)
    ])

    return features


# Load training and testing data separately
def load_dataset(split):
    X = []
    y = []

    for label in ["No", "Yes"]:
        folder = BASE / split / label

        files = sorted(folder.glob("*.wav"))

        print(f"Loading {split}/{label}: {len(files)} files")

        for file in files:
            features = extract_features(file)
            X.append(features)
            y.append(label)

    return np.array(X), np.array(y)


print("\nLoading training data...")
X_train, y_train = load_dataset("train")

print("\nLoading testing data...")
X_test, y_test = load_dataset("test")

print("\nTraining samples:", len(X_train))
print("Testing samples:", len(X_test))

# Build SVM classification pipeline
model = Pipeline([
    ("scaler", StandardScaler()),
    ("svm", SVC(
        kernel="rbf",
        class_weight="balanced"
    ))
])

print("\nTraining Kannada abuse classifier...")
model.fit(X_train, y_train)

# Evaluate on the separate test set
predictions = model.predict(X_test)

print("\n========== MODEL RESULTS ==========")

print("Accuracy:", round(accuracy_score(y_test, predictions), 4))
print("Balanced Accuracy:", round(balanced_accuracy_score(y_test, predictions), 4))

print("\nClassification Report:")
print(classification_report(
    y_test,
    predictions,
    labels=["No", "Yes"],
    zero_division=0
))

print("Confusion Matrix (No, Yes):")
print(confusion_matrix(
    y_test,
    predictions,
    labels=["No", "Yes"]
))

# Save trained model
model_path = OUTPUT / "kannada_abuse_svm.joblib"
joblib.dump(model, model_path)

print("\nModel saved to:", model_path)
print("Training and evaluation completed!")

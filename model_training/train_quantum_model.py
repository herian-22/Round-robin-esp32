#!/usr/bin/env python3
"""
train_quantum_model.py — Latih Model TinyML untuk Prediksi Quantum

Mendukung dua pendekatan:
  - regression: prediksi nilai quantum (DecisionTree / Linear / Keras)
  - classification: prediksi kelas quantum 2-8 (Keras + confusion matrix)

Usage:
  python train_quantum_model.py --mode classification
  python train_quantum_model.py --mode regression --model-type tree

Output:
  - quantum_model.tflite
  - classification_report.txt (jika mode classification)
  - confusion_matrix.csv (jika mode classification)
"""

import argparse
import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression
from sklearn.tree import DecisionTreeRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    accuracy_score,
    classification_report,
    confusion_matrix,
)

try:
    import tensorflow as tf
    HAS_TF = True
except ImportError:
    HAS_TF = False
    print("WARNING: TensorFlow tidak tersedia. Mode classification/TFLite di-skip.")


FEATURE_COLS = ["n_active", "median_rem", "mean_rem", "max_rem"]
LABEL_COL = "optimal_quantum"
QUANTUM_CLASSES = [2, 3, 4, 5, 6, 7, 8]  # kelas quantum 2..8


# ============================================================
# Data loading & split
# ============================================================
def load_and_split(input_path):
    df = pd.read_csv(input_path)
    print(f"Loaded {len(df)} samples from {input_path}")
    print("Feature stats:")
    print(df.describe())
    print("\nDistribusi label quantum:")
    print(df[LABEL_COL].value_counts().sort_index())

    X = df[FEATURE_COLS].values
    y = df[LABEL_COL].values

    # Split 70/15/15
    X_train, X_temp, y_train, y_temp = train_test_split(
        X, y, test_size=0.30, random_state=42, stratify=y
    )
    X_val, X_test, y_val, y_test = train_test_split(
        X_temp, y_temp, test_size=0.50, random_state=42, stratify=y_temp
    )

    print(f"\nSplit -> train={len(X_train)}, val={len(X_val)}, test={len(X_test)}")
    return X_train, X_val, X_test, y_train, y_val, y_test


# ============================================================
# Regression mode
# ============================================================
def train_regression(X_train, X_val, X_test, y_train, y_val, y_test, model_type):
    if model_type == "tree":
        model = DecisionTreeRegressor(max_depth=3, random_state=42)
        print("Model: DecisionTreeRegressor (max_depth=3)")
    elif model_type == "linear":
        model = LinearRegression()
        print("Model: LinearRegression")
    else:
        raise ValueError(f"Unknown model_type: {model_type}")

    model.fit(X_train, y_train)

    y_pred_train = model.predict(X_train)
    y_pred_val = model.predict(X_val)
    y_pred_test = model.predict(X_test)

    print("\n--- Regression Evaluation ---")
    print(f"MAE  train={mean_absolute_error(y_train, y_pred_train):.4f}")
    print(f"MAE  val  ={mean_absolute_error(y_val, y_pred_val):.4f}")
    print(f"MAE  test ={mean_absolute_error(y_test, y_pred_test):.4f}")
    print(f"RMSE test ={np.sqrt(mean_squared_error(y_test, y_pred_test)):.4f}")

    # Evaluasi akurasi "pembulatan" ke kelas quantum
    y_pred_test_rounded = np.clip(np.round(y_pred_test).astype(int), 2, 8)
    acc = accuracy_score(y_test, y_pred_test_rounded)
    print(f"Accuracy (rounded to quantum class): {acc:.4f}")
    return model


# ============================================================
# Classification mode (Keras)
# ============================================================
def train_classification(X_train, X_val, X_test, y_train, y_val, y_test, out_dir):
    if not HAS_TF:
        print("ERROR: TensorFlow belum terpasang. Install dengan: pip install tensorflow")
        return None

    # Encode label: quantum 2..8 -> kelas 0..6
    def encode(y):
        return np.array([QUANTUM_CLASSES.index(int(v)) for v in y])

    y_train_enc = encode(y_train)
    y_val_enc = encode(y_val)
    y_test_enc = encode(y_test)

    num_classes = len(QUANTUM_CLASSES)

    model = tf.keras.Sequential([
        tf.keras.layers.Input(shape=(len(FEATURE_COLS),)),
        tf.keras.layers.Dense(16, activation="relu"),
        tf.keras.layers.Dense(16, activation="relu"),
        tf.keras.layers.Dense(num_classes, activation="softmax"),
    ])
    model.compile(
        optimizer="adam",
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"],
    )
    print("\nModel arsitektur:")
    model.summary()

    history = model.fit(
        X_train, y_train_enc,
        validation_data=(X_val, y_val_enc),
        epochs=60,
        batch_size=32,
        verbose=1,
    )

    # Evaluasi
    train_acc = model.evaluate(X_train, y_train_enc, verbose=0)[1]
    val_acc = model.evaluate(X_val, y_val_enc, verbose=0)[1]
    test_acc = model.evaluate(X_test, y_test_enc, verbose=0)[1]

    print("\n--- Classification Evaluation ---")
    print(f"Train accuracy      : {train_acc:.4f}")
    print(f"Validation accuracy : {val_acc:.4f}")
    print(f"Test accuracy       : {test_acc:.4f}")

    # Prediksi test
    y_prob = model.predict(X_test, verbose=0)
    y_pred_enc = y_prob.argmax(axis=1)
    y_pred_label = np.array([QUANTUM_CLASSES[i] for i in y_pred_enc])

    # Classification report
    target_names = [f"Q{q}" for q in QUANTUM_CLASSES]
    report = classification_report(
        y_test_enc, y_pred_enc,
        labels=list(range(num_classes)),
        target_names=target_names,
        zero_division=0,
    )
    print("\nClassification Report (Test):")
    print(report)

    # Confusion matrix
    cm = confusion_matrix(y_test_enc, y_pred_enc, labels=list(range(num_classes)))
    print("Confusion Matrix (rows=true, cols=pred):")
    header = "true\\pred," + ",".join(target_names)
    print(header)
    for i, row in enumerate(cm):
        print(f"{target_names[i]}," + ",".join(str(x) for x in row))

    # Simpan output evaluasi
    os.makedirs(out_dir, exist_ok=True)

    # Plot training history
    history_plot = os.path.join(out_dir, "training_history.png")
    plt.figure(figsize=(10, 4))
    plt.subplot(1, 2, 1)
    plt.plot(history.history["accuracy"], label="train")
    plt.plot(history.history["val_accuracy"], label="val")
    plt.title("Accuracy")
    plt.xlabel("Epoch")
    plt.ylabel("Accuracy")
    plt.legend()

    plt.subplot(1, 2, 2)
    plt.plot(history.history["loss"], label="train")
    plt.plot(history.history["val_loss"], label="val")
    plt.title("Loss")
    plt.xlabel("Epoch")
    plt.ylabel("Loss")
    plt.legend()
    plt.tight_layout()
    plt.savefig(history_plot, dpi=150)
    plt.close()
    print(f"Saved: {history_plot}")

    # Plot confusion matrix image
    cm_plot = os.path.join(out_dir, "confusion_matrix.png")
    plt.figure(figsize=(7, 6))
    plt.imshow(cm, cmap="Blues")
    plt.title("Confusion Matrix")
    plt.xlabel("Predicted")
    plt.ylabel("True")
    plt.xticks(range(num_classes), target_names)
    plt.yticks(range(num_classes), target_names)
    for i in range(num_classes):
        for j in range(num_classes):
            plt.text(j, i, str(cm[i, j]), ha="center", va="center", color="black")
    plt.tight_layout()
    plt.savefig(cm_plot, dpi=150)
    plt.close()
    print(f"Saved: {cm_plot}")

    report_path = os.path.join(out_dir, "classification_report.txt")
    with open(report_path, "w") as f:
        f.write(f"Train accuracy: {train_acc:.4f}\n")
        f.write(f"Validation accuracy: {val_acc:.4f}\n")
        f.write(f"Test accuracy: {test_acc:.4f}\n\n")
        f.write(report)
    print(f"\nSaved: {report_path}")

    cm_path = os.path.join(out_dir, "confusion_matrix.csv")
    cm_df = pd.DataFrame(cm, index=target_names, columns=target_names)
    cm_df.index.name = "true\\pred"
    cm_df.to_csv(cm_path)
    print(f"Saved: {cm_path}")

    # Export TFLite
    tflite_path = os.path.join(out_dir, "quantum_model.tflite")
    converter = tf.lite.TFLiteConverter.from_keras_model(model)
    converter.optimizations = [tf.lite.Optimize.DEFAULT]
    tflite_model = converter.convert()
    with open(tflite_path, "wb") as f:
        f.write(tflite_model)
    size_kb = len(tflite_model) / 1024
    print(f"Saved: {tflite_path} ({size_kb:.1f} KB)")

    return model


# ============================================================
# Main
# ============================================================
def main():
    parser = argparse.ArgumentParser(description="Train TinyML Quantum Predictor")
    parser.add_argument("--input", default="training_data.csv",
                        help="Path CSV training data")
    parser.add_argument("--mode", choices=["regression", "classification"],
                        default="classification",
                        help="Pendekatan ML")
    parser.add_argument("--model-type", choices=["tree", "linear"],
                        default="tree",
                        help="Model regresi (jika --mode regression)")
    parser.add_argument("--output-dir", default=".",
                        help="Folder output untuk laporan dan model")
    args = parser.parse_args()

    if not os.path.exists(args.input):
        print(f"ERROR: {args.input} tidak ditemukan.")
        print("Jalankan dulu: python generate_training_data.py")
        return

    X_train, X_val, X_test, y_train, y_val, y_test = load_and_split(args.input)

    if args.mode == "regression":
        train_regression(X_train, X_val, X_test, y_train, y_val, y_test,
                         args.model_type)
    else:
        train_classification(X_train, X_val, X_test, y_train, y_val, y_test,
                             args.output_dir)


if __name__ == "__main__":
    main()

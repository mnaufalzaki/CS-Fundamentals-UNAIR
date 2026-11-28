
# 1. Import Library
import os
import random

import pandas as pd
import numpy as np
import seaborn as sns
import matplotlib.pyplot as plt

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import confusion_matrix, classification_report

import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Dense


# Pengaturan awal
DATASET_PATH = "BlaBla.xlsx"
OUTPUT_FOLDER = "output_tm12"

os.makedirs(OUTPUT_FOLDER, exist_ok=True)

# Supaya hasil training lebih stabil/reproducible
random.seed(42)
np.random.seed(42)
tf.random.set_seed(42)


# 2. Load Dataset
data = pd.read_excel(DATASET_PATH)

print("=== 5 Data Pertama ===")
print(data.head())

print("\n=== Informasi Dataset ===")
print(data.info())

print("\n=== Statistik Deskriptif ===")
print(data.describe(include="all"))


# 3. Cek Missing Value sebelum preprocessing
print("\n=== Missing Value Sebelum Preprocessing ===")
print(data.isnull().sum())


# 4. Membersihkan dan Encoding Kolom Umur
# Aturan encoding:
# 1 = <= 20
# 2 = >= 21 dan <= 30
# 3 = >= 31 dan <= 40
# 4 = >= 41 dan <= 50
# 5 = > 50

# Kolom UMUR_TAHUN bisa saja berisi data tidak valid, misalnya huruf.
# errors='coerce' akan mengubah data tidak valid menjadi NaN.
data["UMUR_TAHUN"] = pd.to_numeric(data["UMUR_TAHUN"], errors="coerce")

print("\n=== Missing Value Setelah UMUR_TAHUN Diubah ke Numeric ===")
print(data.isnull().sum())

# Encoding umur menjadi kategori 1 sampai 5
data["Umur"] = np.select(
    [
        data["UMUR_TAHUN"] <= 20,
        (data["UMUR_TAHUN"] >= 21) & (data["UMUR_TAHUN"] <= 30),
        (data["UMUR_TAHUN"] >= 31) & (data["UMUR_TAHUN"] <= 40),
        (data["UMUR_TAHUN"] >= 41) & (data["UMUR_TAHUN"] <= 50),
        data["UMUR_TAHUN"] > 50,
    ],
    [1, 2, 3, 4, 5],
    default=np.nan,
)

# Jika ada nilai umur yang tidak bisa diencoding, gunakan kolom A sebagai backup
# karena pada dataset kolom A sudah berisi kategori umur.
if "A" in data.columns:
    data["Umur"] = data["Umur"].fillna(data["A"])

# Jika masih ada missing value pada Umur, isi dengan modus
if data["Umur"].isnull().sum() > 0:
    data["Umur"] = data["Umur"].fillna(data["Umur"].mode()[0])

print("\n=== Hasil Encoding Umur ===")
print(data[["UMUR_TAHUN", "A", "Umur"]].head(10))
print("\nDistribusi kategori Umur:")
print(data["Umur"].value_counts().sort_index())


# 5. Cek Outlier pada UMUR_TAHUN
# Outlier dicek menggunakan metode IQR.
# Pada tugas ini outlier hanya dianalisis, tidak langsung dihapus.
q1 = data["UMUR_TAHUN"].quantile(0.25)
q3 = data["UMUR_TAHUN"].quantile(0.75)
iqr = q3 - q1
lower_bound = q1 - 1.5 * iqr
upper_bound = q3 + 1.5 * iqr

outlier_umur = data[
    (data["UMUR_TAHUN"] < lower_bound) |
    (data["UMUR_TAHUN"] > upper_bound)
]

print("\n=== Analisis Outlier UMUR_TAHUN ===")
print(f"Q1: {q1}")
print(f"Q3: {q3}")
print(f"IQR: {iqr}")
print(f"Lower Bound: {lower_bound}")
print(f"Upper Bound: {upper_bound}")
print(f"Jumlah outlier umur: {len(outlier_umur)}")
print("Nilai umur yang termasuk outlier:")
print(sorted(outlier_umur["UMUR_TAHUN"].dropna().unique()))

plt.figure(figsize=(8, 4))
sns.boxplot(x=data["UMUR_TAHUN"])
plt.title("Boxplot UMUR_TAHUN")
plt.xlabel("Umur Tahun")
plt.tight_layout()
plt.savefig(os.path.join(OUTPUT_FOLDER, "boxplot_umur.png"), dpi=300)
plt.show()


# 6. Pisahkan Fitur/Input dan Label/Output
# Input  : Umur, B sampai M
# Output : N
fitur = ["Umur", "B", "C", "D", "E", "F", "G", "H", "I", "J", "K", "L", "M"]
label = "N"

X = data[fitur].copy()
y = data[label].copy()

# Pastikan semua fitur dan label berbentuk numeric
for kolom in fitur:
    X[kolom] = pd.to_numeric(X[kolom], errors="coerce")

y = pd.to_numeric(y, errors="coerce")

# Jika ada missing value pada fitur, isi dengan modus masing-masing kolom
for kolom in fitur:
    if X[kolom].isnull().sum() > 0:
        X[kolom] = X[kolom].fillna(X[kolom].mode()[0])

# Jika ada missing value pada label, hapus baris tersebut
valid_index = y.notnull()
X = X[valid_index]
y = y[valid_index].astype(int)

print("\n=== Fitur yang Digunakan ===")
print(X.head())

print("\n=== Distribusi Label N ===")
print(y.value_counts().sort_index())


# 7. Preprocessing Data dengan StandardScaler
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)


# 8. Split Data
# Data training 80% dan data testing 20%
# stratify=y digunakan agar distribusi label train/test tetap seimbang.
X_train, X_test, y_train, y_test = train_test_split(
    X_scaled,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y,
)

print("\n=== Jumlah Data Training dan Testing ===")
print(f"X_train: {X_train.shape}")
print(f"X_test : {X_test.shape}")
print(f"y_train: {y_train.shape}")
print(f"y_test : {y_test.shape}")


# 9. Bangun Model Klasifikasi Deep Learning
# Karena output N adalah 0/1, maka digunakan sigmoid dan binary_crossentropy.
model = Sequential()
model.add(Dense(16, activation="relu", input_shape=(X_train.shape[1],)))
model.add(Dense(8, activation="relu"))
model.add(Dense(1, activation="sigmoid"))

print("\n=== Struktur Model ===")
model.summary()


# 10. Compile dan Train Model
model.compile(
    optimizer="adam",
    loss="binary_crossentropy",
    metrics=["accuracy"],
)

history = model.fit(
    X_train,
    y_train,
    epochs=50,
    batch_size=16,
    validation_data=(X_test, y_test),
    verbose=1,
)


# 11. Visualisasi Accuracy dan Loss saat Training
plt.figure(figsize=(8, 4))
plt.plot(history.history["accuracy"], label="Training Accuracy")
plt.plot(history.history["val_accuracy"], label="Validation Accuracy")
plt.title("Training dan Validation Accuracy")
plt.xlabel("Epoch")
plt.ylabel("Accuracy")
plt.legend()
plt.tight_layout()
plt.savefig(os.path.join(OUTPUT_FOLDER, "training_accuracy.png"), dpi=300)
plt.show()

plt.figure(figsize=(8, 4))
plt.plot(history.history["loss"], label="Training Loss")
plt.plot(history.history["val_loss"], label="Validation Loss")
plt.title("Training dan Validation Loss")
plt.xlabel("Epoch")
plt.ylabel("Loss")
plt.legend()
plt.tight_layout()
plt.savefig(os.path.join(OUTPUT_FOLDER, "training_loss.png"), dpi=300)
plt.show()


# 12. Evaluasi Model
loss, acc = model.evaluate(X_test, y_test, verbose=0)
print(f"\nAkurasi di data uji: {acc * 100:.2f}%")


# 13. Prediksi Data Testing
y_pred_prob = model.predict(X_test)
y_pred = (y_pred_prob > 0.5).astype(int).flatten()


# 14. Confusion Matrix
cm = confusion_matrix(y_test, y_pred)

print("\n=== Confusion Matrix ===")
print(cm)

plt.figure(figsize=(6, 4))
sns.heatmap(
    cm,
    annot=True,
    fmt="d",
    cmap="Blues",
    xticklabels=[0, 1],
    yticklabels=[0, 1],
)
plt.xlabel("Predicted")
plt.ylabel("Actual")
plt.title("Confusion Matrix")
plt.tight_layout()
plt.savefig(os.path.join(OUTPUT_FOLDER, "confusion_matrix.png"), dpi=300)
plt.show()


# 15. Laporan Klasifikasi
print("\nClassification Report:")
print(classification_report(y_test, y_pred, zero_division=0))


# 16. Simpan Model
# Opsional, tetapi berguna sebagai bukti model berhasil dibuat.
model.save(os.path.join(OUTPUT_FOLDER, "model_deep_learning.keras"))
print(f"\nModel dan gambar evaluasi berhasil disimpan di folder: {OUTPUT_FOLDER}")



print(classification_report(y_test, y_pred, zero_division=0))
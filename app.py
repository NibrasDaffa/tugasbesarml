# -*- coding: utf-8 -*-
"""
Aplikasi Web Prediksi Harga Rumah - PT Rumah Impian Properti
Tugas Besar Machine Learning Bagian 3 (Implementasi Model Goodfit .pth ke Aplikasi Web VueJS + Flask)
"""
import os
import joblib
import numpy as np
import pandas as pd
from flask import Flask, jsonify, render_template, request

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "model", "model_harga_rumah_goodfit.pth")

app = Flask(__name__)

# Memuat model Machine Learning (.pth) yang sudah diunduh dari Google Colab ke dalam source code
if not os.path.exists(MODEL_PATH):
    raise FileNotFoundError(f"File model tidak ditemukan di: {MODEL_PATH}")

MODEL_BUNDLE = joblib.load(MODEL_PATH)
PIPELINE = MODEL_BUNDLE["pipeline"]
YR_REF = int(MODEL_BUNDLE.get("yr_ref", 2010))

NEIGHBORHOOD_NAMES = {
    "NoRidge": "Northridge (Kawasan Elit Utara)",
    "NridgHt": "Northridge Heights (Perumahan Mewah)",
    "StoneBr": "Stone Brook (Cluster Eksklusif)",
    "Timber": "Timberland (Asri & Modern)",
    "Veenker": "Veenker (Dekat Taman Kota)",
    "Somerst": "Somerset (Perumahan Baru)",
    "ClearCr": "Clear Creek (Lingkungan Tenang)",
    "Crawfor": "Crawford (Klasik Strategis)",
    "CollgCr": "College Creek (Favorit Keluarga Muda)",
    "Blmngtn": "Bloomington Heights",
    "Gilbert": "Gilbert (Suburban Berkembang)",
    "NWAmes": "Northwest Ames",
    "SawyerW": "Sawyer West",
    "Mitchel": "Mitchell",
    "NAmes": "North Ames (Kawasan Terluas)",
    "NPkVill": "Northpark Villa",
    "SWISU": "South & West University",
    "Blueste": "Bluestem",
    "Sawyer": "Sawyer",
    "OldTown": "Old Town (Pusat Kota Lama)",
    "Edwards": "Edwards (Dekat Kampus)",
    "BrkSide": "Brookside",
    "BrDale": "Briardale",
    "IDOTRR": "Iowa DOT & Rail Road",
    "MeadowV": "Meadow Village",
}


def build_feature_row(payload: dict) -> dict:
    """Validasi input User Interface dan hitung fitur turunan (Feature Engineering)."""
    overall_qual = int(np.clip(int(payload.get("OverallQual", 7)), 1, 10))
    gr_liv_area = float(np.clip(float(payload.get("GrLivArea", 1800)), 300, 6000))
    total_bsmt_sf = float(np.clip(float(payload.get("TotalBsmtSF", 900)), 0, 4000))
    lot_area = float(np.clip(float(payload.get("LotArea", 9500)), 1000, 100000))
    garage_cars = int(np.clip(int(payload.get("GarageCars", 2)), 0, 4))
    full_bath = int(np.clip(int(payload.get("FullBath", 2)), 0, 4))
    half_bath = int(np.clip(int(payload.get("HalfBath", 1)), 0, 3))
    fireplaces = int(np.clip(int(payload.get("Fireplaces", 1)), 0, 4))
    year_built = int(np.clip(int(payload.get("YearBuilt", 2005)), 1872, 2026))
    year_remod = int(np.clip(int(payload.get("YearRemodAdd", year_built)), year_built, 2026))
    neighborhood = str(payload.get("Neighborhood", "CollgCr")).strip() or "CollgCr"

    ref_yr = max(YR_REF, year_built, year_remod)
    total_sf = total_bsmt_sf + gr_liv_area
    house_age = max(0, ref_yr - year_built)
    remod_age = max(0, ref_yr - year_remod)
    total_bath = full_bath + 0.5 * half_bath

    return {
        "OverallQual": overall_qual,
        "GrLivArea": gr_liv_area,
        "TotalBsmtSF": total_bsmt_sf,
        "LotArea": lot_area,
        "GarageCars": garage_cars,
        "FullBath": full_bath,
        "HalfBath": half_bath,
        "Fireplaces": fireplaces,
        "YearBuilt": year_built,
        "YearRemodAdd": year_remod,
        "Neighborhood": neighborhood,
        "TotalSF": total_sf,
        "HouseAge": house_age,
        "RemodAge": remod_age,
        "TotalBath": total_bath,
    }


@app.route("/")
def index():
    """Menampilkan halaman utama User Interface berbasis VueJS 3."""
    return render_template("index.html")


@app.route("/api/model-info", methods=["GET"])
def model_info():
    """Mengembalikan informasi metadata model .pth, daftar lokasi, dan feature importance."""
    nb_list = []
    for item in MODEL_BUNDLE.get("neighborhoods", []):
        code = item["code"]
        nb_list.append({
            "code": code,
            "label": NEIGHBORHOOD_NAMES.get(code, code),
            "median_usd": item["median_usd"],
        })
    return jsonify({
        "status": "ok",
        "model_file": "model/model_harga_rumah_goodfit.pth",
        "algorithm": MODEL_BUNDLE.get("algorithm"),
        "metrics": MODEL_BUNDLE.get("metrics", {}),
        "neighborhoods": nb_list,
        "feature_importances": MODEL_BUNDLE.get("feature_importances", [])[:8],
    })


@app.route("/api/predict", methods=["POST"])
def predict():
    """Endpoint prediksi harga jual rumah menggunakan model Goodfit .pth."""
    try:
        payload = request.get_json(silent=True) or {}
        row = build_feature_row(payload)
        df_input = pd.DataFrame([row])[MODEL_BUNDLE["model_features"]]

        pred_log = float(PIPELINE.predict(df_input)[0])
        pred_usd = float(np.expm1(pred_log))

        mape_pct = float(MODEL_BUNDLE.get("metrics", {}).get("test_mape_pct", 9.0))
        margin = pred_usd * (mape_pct / 100.0)
        kurs_idr = 15800.0

        return jsonify({
            "status": "ok",
            "predicted_price_usd": round(pred_usd, 2),
            "predicted_price_idr": round(pred_usd * kurs_idr, 0),
            "range_low_usd": round(max(0.0, pred_usd - margin), 2),
            "range_high_usd": round(pred_usd + margin, 2),
            "mape_pct": mape_pct,
            "neighborhood_label": NEIGHBORHOOD_NAMES.get(row["Neighborhood"], row["Neighborhood"]),
            "engineered_features": {
                "TotalSF": round(row["TotalSF"], 1),
                "TotalM2": round(row["TotalSF"] * 0.092903, 1),
                "HouseAge": row["HouseAge"],
                "RemodAge": row["RemodAge"],
                "TotalBath": row["TotalBath"],
            },
        })
    except Exception as exc:
        return jsonify({"status": "error", "message": str(exc)}), 400


if __name__ == "__main__":
    print("=" * 68)
    print(" Aplikasi Web Prediksi Harga Rumah (VueJS 3 + Flask)")
    print(f" Model Aktif : {MODEL_PATH}")
    print(" Buka di Browser : http://127.0.0.1:5000")
    print("=" * 68)
    app.run(host="127.0.0.1", port=5000, debug=False)

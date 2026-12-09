const { createApp, ref, computed, onMounted } = Vue;

createApp({
  setup() {
    const loading = ref(false);
    const modelInfo = ref(null);
    const neighborhoods = ref([
      { code: "CollgCr", label: "College Creek (Favorit Keluarga Muda)", median_usd: 197200 },
      { code: "NridgHt", label: "Northridge Heights (Perumahan Mewah)", median_usd: 315000 },
      { code: "NAmes", label: "North Ames (Kawasan Terluas)", median_usd: 140000 },
    ]);

    const form = ref({
      OverallQual: 7,
      Neighborhood: "CollgCr",
      GrLivArea: 1850,
      TotalBsmtSF: 950,
      LotArea: 9600,
      GarageCars: 2,
      YearBuilt: 2005,
      YearRemodAdd: 2006,
      FullBath: 2,
      HalfBath: 1,
      Fireplaces: 1,
    });

    const result = ref(null);
    const history = ref([]);

    const qualityDescriptions = {
      1: "Sangat Buruk",
      2: "Buruk",
      3: "Kurang",
      4: "Di Bawah Rata-rata",
      5: "Standar / Rata-rata",
      6: "Cukup Baik",
      7: "Baik ( Standar Modern )",
      8: "Sangat Baik",
      9: "Mewah / Premium",
      10: "Sangat Mewah / Istimewa",
    };

    const qualityLabel = computed(() => qualityDescriptions[form.value.OverallQual] || "Baik");

    function formatNumber(num) {
      if (num === null || num === undefined) return "0";
      return Math.round(Number(num)).toLocaleString("en-US");
    }

    async function loadModelInfo() {
      try {
        const res = await fetch("/api/model-info");
        const data = await res.json();
        if (data.status === "ok") {
          modelInfo.value = data;
          if (data.neighborhoods && data.neighborhoods.length > 0) {
            neighborhoods.value = data.neighborhoods;
          }
        }
      } catch (err) {
        console.error("Gagal memuat info model:", err);
      }
    }

    async function submitPredict() {
      loading.value = true;
      try {
        const res = await fetch("/api/predict", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(form.value),
        });
        const data = await res.json();
        if (data.status === "ok") {
          result.value = data;
          history.value.unshift({
            neighborhood: data.neighborhood_label,
            qual: form.value.OverallQual,
            totalSf: data.engineered_features.TotalSF,
            year: form.value.YearBuilt,
            garage: form.value.GarageCars,
            priceUsd: data.predicted_price_usd,
          });
          if (history.value.length > 6) history.value.pop();
        }
      } catch (err) {
        alert("Terjadi kesalahan saat menghubungi server prediksi.");
      } finally {
        loading.value = false;
      }
    }

    function applyPreset(kind) {
      if (kind === "keluarga") {
        form.value = {
          OverallQual: 7, Neighborhood: "CollgCr", GrLivArea: 1850, TotalBsmtSF: 950,
          LotArea: 9600, GarageCars: 2, YearBuilt: 2005, YearRemodAdd: 2006,
          FullBath: 2, HalfBath: 1, Fireplaces: 1,
        };
      } else if (kind === "eksekutif") {
        form.value = {
          OverallQual: 9, Neighborhood: "NridgHt", GrLivArea: 2850, TotalBsmtSF: 1650,
          LotArea: 14200, GarageCars: 3, YearBuilt: 2008, YearRemodAdd: 2009,
          FullBath: 3, HalfBath: 1, Fireplaces: 2,
        };
      } else {
        form.value = {
          OverallQual: 5, Neighborhood: "NAmes", GrLivArea: 1120, TotalBsmtSF: 720,
          LotArea: 7500, GarageCars: 1, YearBuilt: 1972, YearRemodAdd: 1995,
          FullBath: 1, HalfBath: 0, Fireplaces: 0,
        };
      }
      submitPredict();
    }

    onMounted(async () => {
      await loadModelInfo();
      await submitPredict();
    });

    return {
      loading,
      modelInfo,
      neighborhoods,
      form,
      result,
      history,
      qualityLabel,
      formatNumber,
      submitPredict,
      applyPreset,
    };
  },
}).mount("#app");

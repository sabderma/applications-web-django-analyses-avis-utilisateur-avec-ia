<template>
  <div style="max-width: 980px; margin: 30px auto; padding: 0 12px;">
    <div style="display:flex; justify-content:space-between; align-items:center; gap:12px;">
      <h2 style="margin:0;">Admin Dashboard</h2>
      <div style="display:flex; gap:10px;">
        <button @click="$router.push('/reviews')">Voir avis</button>
        <button @click="logout">Logout</button>
      </div>
    </div>

    <div style="margin-top:14px; display:flex; gap:10px; align-items:center;">
      <button @click="loadStats" :disabled="loading">{{ loading ? "..." : "Rafraîchir" }}</button>
      <span v-if="err" style="color:#c00;">{{ err }}</span>
    </div>


    <div v-if="statsObj" style="display:grid; grid-template-columns: repeat(3, 1fr); gap:12px; margin-top:14px;">
      <div style="border:1px solid #eee; border-radius:10px; padding:14px;">
        <div style="opacity:.7; font-size:14px;">Total avis</div>
        <div style="font-size:26px; font-weight:700;">{{ statsObj.total_reviews }}</div>
      </div>

      <div style="border:1px solid #eee; border-radius:10px; padding:14px;">
        <div style="opacity:.7; font-size:14px;">Total analyses</div>
        <div style="font-size:26px; font-weight:700;">{{ statsObj.total_analyses }}</div>
      </div>

      <div style="border:1px solid #eee; border-radius:10px; padding:14px;">
        <div style="opacity:.7; font-size:14px;">Score moyen</div>
        <div style="font-size:26px; font-weight:700;">
          {{ statsObj.avg_score == null ? "-" : round2(statsObj.avg_score) }}
        </div>
      </div>
    </div>


    <div v-if="statsObj" style="display:grid; grid-template-columns: 1.2fr .8fr; gap:12px; margin-top:12px;">
      <!-- Sentiment -->
      <div style="border:1px solid #eee; border-radius:10px; padding:14px;">
        <h3 style="margin:0 0 10px;">Répartition des sentiments</h3>

        <div v-for="row in sentimentRows" :key="row.label" style="margin:10px 0;">
          <div style="display:flex; justify-content:space-between; font-size:14px;">
            <b>{{ row.label }}</b>
            <span>{{ row.value }} ({{ row.percent }}%)</span>
          </div>

          <!-- barre -->
          <div style="height:10px; background:#f2f2f2; border-radius:999px; overflow:hidden; margin-top:6px;">
            <div :style="barStyle(row.percent)"></div>
          </div>
        </div>
      </div>

      <!-- Topics -->
      <div style="border:1px solid #eee; border-radius:10px; padding:14px;">
        <h3 style="margin:0 0 10px;">Top topics</h3>

        <div v-if="topTopics.length === 0" style="opacity:.7;">Aucun topic</div>

        <div v-for="t in topTopics" :key="t.topic" style="display:flex; justify-content:space-between; padding:8px 0; border-bottom:1px solid #f3f3f3;">
          <span>{{ t.topic }}</span>
          <b>{{ t.count }}</b>
        </div>
      </div>
    </div>

 
    <div v-if="statsObj" style="border:1px solid #eee; border-radius:10px; padding:14px; margin-top:12px;">
      <h3 style="margin:0 0 10px;">Avis récents</h3>

      <div v-if="recent.length === 0" style="opacity:.7;">Aucun avis</div>

      <div v-for="r in recent" :key="r.id" style="border:1px solid #f0f0f0; border-radius:10px; padding:12px; margin:10px 0;">
        <div style="display:flex; justify-content:space-between; gap:10px;">
          <b>#{{ r.id }} — {{ r.sentiment || "Non analysé" }}</b>
          <small style="opacity:.8;">{{ fmtDate(r.created_at) }}</small>
        </div>

        <p style="margin:8px 0;">{{ r.texte }}</p>

        <div style="display:flex; gap:12px; flex-wrap:wrap; font-size:14px; opacity:.9;">
          <span><b>Score:</b> {{ r.score == null ? "-" : round2(r.score) }}</span>
          <span><b>Topics:</b> {{ (r.topics && r.topics.length) ? r.topics.join(", ") : "-" }}</span>
        </div>
      </div>
    </div>

    <!-- fallback -->
    <div v-if="!statsObj && !loading" style="margin-top:16px; opacity:.7;">
      Cliquez sur “Rafraîchir” pour charger les stats.
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from "vue";
import { useRouter } from "vue-router";
import api from "../api";
import { clearAuth } from "../auth";

const router = useRouter();
const err = ref("");
const loading = ref(false);

const statsObj = ref(null);

function logout() {
  clearAuth();
  router.push("/login");
}

function round2(x) {
  return Math.round(x * 100) / 100;
}

function fmtDate(iso) {
  if (!iso) return "-";
  const d = new Date(iso);
  return d.toLocaleString();
}

function barStyle(percent) {
  const p = Math.max(0, Math.min(100, Number(percent) || 0));
  return {
    width: p + "%",
    height: "100%",
    background: "#222",
  };
}

const sentimentRows = computed(() => {
  const g = statsObj.value?.graph?.sentiment;
  if (!g) return [];
  const labels = g.labels || [];
  const values = g.values || [];
  const percent = g.percent || [];
  return labels.map((lab, i) => ({
    label: lab,
    value: values[i] ?? 0,
    percent: percent[i] ?? 0,
  }));
});

const topTopics = computed(() => {
  const g = statsObj.value?.graph?.topics;
  if (!g) return [];
  const labels = g.labels || [];
  const values = g.values || [];
  return labels.map((t, i) => ({ topic: t, count: values[i] ?? 0 }));
});

const recent = computed(() => statsObj.value?.recent_reviews || []);

async function loadStats() {
  err.value = "";
  loading.value = true;
  try {
    const res = await api.get("/api/ai/stats/");
    statsObj.value = res.data;
  } catch (e) {
    err.value = "Impossible de charger les stats (êtes-vous admin ?)";
  } finally {
    loading.value = false;
  }
}

onMounted(loadStats);
</script>
 
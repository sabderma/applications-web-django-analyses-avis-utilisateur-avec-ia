<template>
  <div style="max-width: 900px; margin: 30px auto;">
    <div style="display:flex; justify-content:space-between; align-items:center;">
      <h2>Avis</h2>
      <div>
        <span style="margin-right:12px;">Connecté : <b>{{ username }}</b></span>
        <button @click="logout">Logout</button>
      </div>
    </div>

    <div v-if="!is_admin" style="border:1px solid #ddd; padding:12px; margin: 12px 0;">
      <h3>Écrire un avis</h3>
      <textarea v-model="texte" rows="3" placeholder="Ton avis..." style="width:100%;"></textarea>

      <div style="display:flex; gap:10px; margin-top:10px;">
        <input v-model.number="note" type="number" min="0" max="5" placeholder="note /5" />
        <input v-model="source" placeholder="source (web, google...)" />
        <button @click="createReview" :disabled="loading">
          {{ loading ? "..." : "Publier" }}
        </button>
      </div>

      <p v-if="msg" style="color:green;">{{ msg }}</p>
      <p v-if="err" style="color:red;">{{ err }}</p>
    </div>


    <div v-else style="border:1px solid #eee; padding:12px; margin: 12px 0;">
      <b>Mode admin :</b> consultation des avis + accès stats/analyse IA.
    </div>

    <div v-if="loadingList">Chargement...</div>

    <div v-for="r in reviews" :key="r.id" style="border:1px solid #eee; padding:12px; margin: 10px 0;">
      <div style="display:flex; justify-content:space-between;">
        <b>
          <span v-if="is_admin">id{{ r.id }} — </span>
          {{ r.user }}
        </b>

        <small>{{ new Date(r.created_at).toLocaleString() }}</small>
      </div>
      <p style="margin:8px 0;">{{ r.texte }}</p>
      <div style="display:flex; gap:10px;">
        <span v-if="r.note != null">⭐ {{ r.note }}/5</span>
        <span v-if="r.source">Source: {{ r.source }}</span>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from "vue";
import { useRouter } from "vue-router";
import api from "../api";
import { clearAuth, getUsername, isAdmin } from "../auth";

const router = useRouter();

const is_admin = ref(isAdmin());
const username = ref(getUsername());

const reviews = ref([]);
const loadingList = ref(false);

const texte = ref("");
const note = ref(5);
const source = ref("web");
const loading = ref(false);
const msg = ref("");
const err = ref("");

async function loadReviews() {
  loadingList.value = true;
  try {
    const res = await api.get("/api/reviews/");
    reviews.value = res.data;
  } finally {
    loadingList.value = false;
  }
}

async function createReview() {

  if (is_admin.value) return;

  msg.value = "";
  err.value = "";
  loading.value = true;

  try {
    await api.post("/api/reviews/", {
      texte: texte.value,
      note: note.value,
      source: source.value,
    });

    texte.value = "";
    msg.value = "Avis publié ";
    await loadReviews();
  } catch (e) {
    err.value = "Erreur publication";
  } finally {
    loading.value = false;
  }
}

function logout() {
  clearAuth();
  router.push("/login");
}

onMounted(loadReviews);
</script>

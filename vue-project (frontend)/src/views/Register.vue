<template>
  <div style="max-width: 420px; margin: 40px auto;">
    <h2>Inscription</h2>

    <form @submit.prevent="register" style="display:flex; flex-direction:column; gap:10px;">
      <input v-model="username" placeholder="username" required />
      <input v-model="email" type="email" placeholder="email (optionnel)" />
      <input v-model="password" type="password" placeholder="password" required />
      <button type="submit" :disabled="loading">{{ loading ? "..." : "Créer mon compte" }}</button>
    </form>

    <p v-if="error" style="color:red; margin-top:10px;">{{ error }}</p>
    <p style="margin-top:10px;">
      Déjà un compte ?
      <a href="/login" @click.prevent="goLogin">Se connecter</a>
    </p>
  </div>
</template>

<script setup>
import { ref } from "vue";
import { useRouter } from "vue-router";
import api from "../api";
import { setAuth, isAdmin } from "../auth";

const router = useRouter();
const username = ref("");
const email = ref("");
const password = ref("");
const loading = ref(false);
const error = ref("");

function goLogin() {
  router.push("/login");
}

async function register() {
  error.value = "";
  loading.value = true;

  try {
    const res = await api.post("/api/accounts/register/", {
      username: username.value,
      email: email.value || undefined,
      password: password.value,
    });

    
    setAuth({
      token: res.data.token,
      username: username.value,
      is_admin: false,
    });

    if (isAdmin()) router.push("/admin");
    else router.push("/reviews");
  } catch (e) {
  
    const data = e?.response?.data;
    if (data && typeof data === "object") {
      const firstKey = Object.keys(data)[0];
      error.value = Array.isArray(data[firstKey]) ? data[firstKey][0] : "Erreur inscription";
    } else {
      error.value = "Erreur inscription";
    }
  } finally {
    loading.value = false;
  }
}
</script>

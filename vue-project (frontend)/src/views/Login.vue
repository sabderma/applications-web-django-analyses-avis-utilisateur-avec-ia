<template>
  <div style="max-width: 420px; margin: 40px auto;">
    <h2>Connexion</h2>

    <form @submit.prevent="login" style="display:flex; flex-direction:column; gap:10px;">
      <input v-model="username" placeholder="username" required />
      <input v-model="password" type="password" placeholder="password" required />
      <button type="submit" :disabled="loading">{{ loading ? "..." : "Se connecter" }}</button>
    </form>

    <p v-if="error" style="color:red; margin-top:10px;">{{ error }}</p>
    <p style="margin-top:10px;">
       Pas de compte ?
      <a href="/register" @click.prevent="router.push('/register')">Créer un compte</a>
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
const password = ref("");
const loading = ref(false);
const error = ref("");

async function login() {
  error.value = "";
  loading.value = true;
  try {
    const res = await api.post("/api/accounts/login/", {
      username: username.value,
      password: password.value,
    });

    setAuth(res.data);

    if (isAdmin()) router.push("/admin");
    else router.push("/reviews");
  } catch (e) {
    error.value = e?.response?.data?.error || "Erreur login";
  } finally {
    loading.value = false;
  }
}
function goRegister() {
  router.push("/register");
}

</script>

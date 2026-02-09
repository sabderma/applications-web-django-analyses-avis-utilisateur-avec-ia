import { createRouter, createWebHistory } from "vue-router";
import Login from "../views/Login.vue";
import Reviews from "../views/Reviews.vue";
import AdminDashboard from "../views/AdminDashboard.vue";
import { isLoggedIn, isAdmin } from "../auth";
import Register from "../views/Register.vue";


const routes = [
  { path: "/", redirect: "/reviews" },
  { path: "/login", component: Login },
  { path: "/register", component: Register },


  { path: "/reviews", component: Reviews, meta: { requiresAuth: true } },
  { path: "/admin", component: AdminDashboard, meta: { requiresAuth: true, adminOnly: true } },
];

const router = createRouter({
  history: createWebHistory(),
  routes,
});

router.beforeEach((to) => {
  if (to.meta.requiresAuth && !isLoggedIn()) return "/login";
  if (to.meta.adminOnly && !isAdmin()) return "/reviews";
  return true;
});

export default router;

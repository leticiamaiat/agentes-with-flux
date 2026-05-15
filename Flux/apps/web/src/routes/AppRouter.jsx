import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import PrivateRoute from "./PrivateRoute";
import PrivateLayout from "../components/layout/PrivateLayout";

import Login from "../pages/auth/Login";
import Register from "../pages/auth/Register";
import Home from "../pages/Home";
import Content from "../pages/Content";
import SinglePost from "../pages/SinglePost";
import Notifications from "../pages/Notifications";
import Profile from "../pages/Profile";
import Dashboard from "../pages/Dashboard";
import History from "../pages/History";
import AgentHistory from "../pages/AgentHistory";
import PAP from "../pages/PAP";
import Empresas from "../pages/Empresas";
import Diagnostico from "../pages/Diagnostico";
import ForgotPassword from "../pages/ForgotPassword";
import Recover from "../pages/Recover";

export default function AppRouter() {
  return (
    <BrowserRouter>
      <Routes>
        {/* ROTAS PÚBLICAS - Devem estar FORA do PrivateRoute */}
        <Route path="/login" element={<Login />} />
        <Route path="/register" element={<Register />} />
        <Route path="/forgot-password" element={<ForgotPassword />} />
        <Route path="/recover" element={<Recover />} />

        {/* Rotas privadas */}
        <Route element={<PrivateRoute />}>
          <Route element={<PrivateLayout />}>
            <Route path="/" element={<Home />} />
            <Route path="/content" element={<Content />} />
            <Route path="/content/:id" element={<SinglePost />} />
            <Route path="/notifications" element={<Notifications />} />
            <Route path="/profile" element={<Profile />} />
            <Route path="/dashboard" element={<Dashboard />} />
            <Route path="/history" element={<History />} />
            <Route path="/agent-history" element={<AgentHistory />} />
            <Route path="/pap" element={<PAP />} />
            <Route path="/empresas" element={<Empresas />} />
            <Route path="/diagnostico" element={<Diagnostico />} />
          </Route>
        </Route>

        {/* Fallback */}
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </BrowserRouter>
  );
}
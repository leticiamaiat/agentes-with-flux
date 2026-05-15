import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { Eye, EyeOff, Loader2 } from "lucide-react";
import { useAuthStore } from "../../store/useAuthStore";
import FluxRFLogo from "./../../assets/FluxRFLogo.svg";
import * as React from "react";

export default function Login() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const { login, isLoading, error, clearError } = useAuthStore();
  const navigate = useNavigate();

  const handleSubmit = async (e: { preventDefault: () => void; }) => {
    e.preventDefault();
    clearError();
    const result = await login(email, password);
    if (result.success) navigate("/");
  };

  return (
    <div className="min-h-screen flex bg-[#000000]">

      {/* ── Lado esquerdo: logo FluxRF ── */}
      <div className="hidden lg:flex w-1/2 relative items-center justify-center overflow-hidden">
        {/* Gradiente radial de fundo — replica o paint0_radial do SVG */}
        <div
          className="absolute inset-0"
          style={{
            background:
                "#000",
          }}
        />

        {/* Glow decorativo */}
        <div className="absolute top-1/3 left-1/3 w-80 h-80 rounded-full bg-gray-400/10 blur-3xl pointer-events-none" />
        <div className="absolute bottom-1/4 right-1/4 w-48 h-48 rounded-full bg-gray-300/10 blur-3xl pointer-events-none" />


        {/* Borda direita sutil */}
        <div className="absolute right-0 top-0 h-full w-px bg-gradient-to-b from-transparent via-white/8 to-transparent" />

        {/* Logo */}
        <div className="relative z-10 flex items-center justify-center w-full h-full px-16">
          <img
            src={FluxRFLogo}
            alt="Flux Reframe"
            className="w-full max-w-xs object-contain select-none"
            draggable={false}
          />
        </div>
      </div>

      {/* ── Lado direito: formulário ── */}
      <div className="flex-1 flex items-center justify-center px-8 py-12 relative">
        {/* Gradiente de fundo direito */}
        <div
          className="absolute inset-0"
          style={{
            background:
              "#000",
          }}
        />

        {/* Glow mobile */}
        <div className="absolute top-1/4 left-1/2 -translate-x-1/2 w-80px h-80px bg-gray-400/10 blur-[100px] pointer-events-none lg:hidden" />
        <div className="absolute bottom-1/4 left-1/2 -translate-x-1/2 w-150px h-150px bg-gray-300/10 blur-[100px] pointer-events-none lg:hidden" />


        <div className="relative z-10 w-full max-w-sm">

          {/* Logo mobile (só aparece em telas pequenas) */}
          <div className="flex justify-center mb-8 lg:hidden">
            <img src={FluxRFLogo} alt="Flux Reframe" className="w-48 object-contain" />
          </div>


          {/* Header */}
          <div className="mb-8 text-center lg:text-left">
            <h2 className="text-2xl font-semibold text-white tracking-tight">
                Bem-vindo ao FLUX
            </h2>
            <p className="text-white/40 text-sm mt-1">
                Insira suas credenciais para gerenciar seu espaço de trabalho.
            </p>
            </div>

          {/* Form */}
          <form onSubmit={handleSubmit} className="space-y-5">

            {/* Email */}
            <div className="space-y-1.5">
              <label className="block text-white text-xs font-medium tracking-widest">
                Email do usuário
              </label>
              <input
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="Informe seu email"
                required
                className="w-full bg-white/4 border border-white/8 rounded-xl px-4 py-3.5 text-white text-sm placeholder-white/18 focus:outline-none focus:border-violet-500/40 focus:bg-white/6 transition-all duration-200"
              />
            </div>

            {/* Senha */}
            <div className="space-y-1.5">
              <div className="flex items-center justify-between">
                <label className="block text-white text-xs font-medium tracking-widest">
                  Senha
                </label>
                <button
                  type="button"
                  className="text-violet-400/70 text-xs hover:text-violet-300 transition-colors"
                ><Link
                  to="/forgot-password">
                  Esqueci minha senha
                  </Link>
                </button>
              </div>
              <div className="relative">
                <input
                  type={showPassword ? "text" : "password"}
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="Informe sua senha"
                  required
                  className="w-full bg-white/4 border border-white/8 rounded-xl px-4 py-3.5 pr-12 text-white text-sm placeholder-white/18 focus:outline-none focus:border-violet-500/40 focus:bg-white/6 transition-all duration-200"
                />
                <button
                  type="button"
                  onClick={() => setShowPassword(!showPassword)}
                  className="absolute right-4 top-1/2 -translate-y-1/2 text-white/25 hover:text-white/50 transition-colors"
                >
                  {showPassword ? <EyeOff size={16} /> : <Eye size={16} />}
                </button>
              </div>
            </div>

            {/* Erro */}
            {error && (
              <div className="bg-red-500/8 border border-red-500/15 rounded-xl px-4 py-3">
                <p className="text-red-400 text-sm">{error}</p>
              </div>
            )}

            {/* Botão */}
            <button
              type="submit"
              disabled={isLoading}
              className="w-full bg-gradient-to-r from-violet-600 to-violet-500 hover:from-violet-500 hover:to-violet-400 active:scale-[0.98] text-white text-sm font-semibold py-3.5 rounded-xl transition-all duration-200 disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2 mt-2 shadow-lg shadow-violet-500/20"
            >
              {isLoading ? (
                <>
                  <Loader2 size={16} className="animate-spin" />
                  Entrando...
                </>
              ) : (
                "Entrar"
              )}
            </button>
          </form>

          {/* Link registro */}
          <p className="text-center text-white/35 text-sm mt-8">
            Não tem uma conta?{" "}
            <Link
              to="/register"
              className="text-violet-400 hover:text-violet-300 transition-colors font-medium"
            >
              Cadastre-se
            </Link>
          </p>
        </div>
      </div>
    </div>
  );
}
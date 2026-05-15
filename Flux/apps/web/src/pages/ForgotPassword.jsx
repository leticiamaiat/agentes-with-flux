import { useState } from "react";
import { Link, useNavigate } from "react-router-dom"; // Importamos o useNavigate
import { Loader2 } from "lucide-react";
import { useAuthStore } from "../store/useAuthStore";
import FluxRFLogo from "../assets/FluxRFLogo.svg";

export default function ForgotPassword() {
  const [email, setEmail] = useState("");
  const { forgotPassword, isLoading, error, clearError } = useAuthStore();
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    clearError();
    
    await forgotPassword(email);

    navigate("/recover");
  };

  return (
    <div className="min-h-screen flex bg-[#000000]">
      {/* Lado Esquerdo - Visual */}
      <div className="hidden lg:flex w-1/2 relative items-center justify-center overflow-hidden">
        <div className="absolute inset-0 bg-[#000]" />
        
        <div className="absolute top-1/3 left-1/3 w-80 h-80 rounded-full bg-gray-400/10 blur-3xl pointer-events-none" />
        <div className="absolute bottom-1/4 right-1/4 w-48 h-48 rounded-full bg-gray-300/10 blur-3xl pointer-events-none" />
        <div className="absolute right-0 top-0 h-full w-px bg-gradient-to-b from-transparent via-white/8 to-transparent" />

        <div className="relative z-10 flex items-center justify-center w-full h-full px-16">
          <img
            src={FluxRFLogo}
            alt="Flux Reframe"
            className="w-full max-w-xs object-contain select-none"
            draggable={false}
          />
        </div>
      </div>

      {/* Lado Direito - Formulário */}
      <div className="flex-1 flex items-center justify-center px-8 py-12 relative">
        <div className="absolute inset-0 bg-[#000]" />

        <div className="absolute top-1/4 left-1/2 -translate-x-1/2 w-20 h-20 bg-gray-400/10 blur-[100px] pointer-events-none lg:hidden" />

        <div className="relative z-10 w-full max-w-sm">
          <div className="flex justify-center mb-8 lg:hidden">
            <img src={FluxRFLogo} alt="Flux Reframe" className="w-48 object-contain" />
          </div>

          <div className="mb-8 text-center lg:text-left">
            <h2 className="text-2xl font-semibold text-white tracking-tight">
              Esqueceu sua senha?
            </h2>
            <p className="text-white/40 text-sm mt-1">
              Insira seu e-mail e enviaremos as instruções para redefinir sua senha.
            </p>
          </div>

          <form onSubmit={handleSubmit} className="space-y-5">
            <div className="space-y-1.5">
              <label className="block text-white text-xs font-medium tracking-widest uppercase">
                E-mail do usuário
              </label>
              <input
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="Informe seu email"
                required
                className="w-full bg-white/5 border border-white/10 rounded-xl px-4 py-3.5 text-white text-sm placeholder-white/20 focus:outline-none focus:border-violet-500/50 focus:bg-white/10 transition-all duration-200"
              />
            </div>

            {error && (
              <div className="bg-red-500/10 border border-red-500/20 rounded-xl px-4 py-3">
                <p className="text-red-400 text-sm">{error}</p>
              </div>
            )}

            <button
              type="submit"
              disabled={isLoading}
              className="w-full bg-gradient-to-r from-violet-600 to-violet-500 hover:from-violet-500 hover:to-violet-400 active:scale-[0.98] text-white text-sm font-semibold py-3.5 rounded-xl transition-all duration-200 disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2 shadow-lg shadow-violet-500/20"
            >
              {isLoading ? (
                <>
                  <Loader2 size={18} className="animate-spin" />
                  Enviando...
                </>
              ) : (
                "Enviar link de recuperação"
              )}
            </button>
          </form>

          <div className="mt-8 text-center">
            <Link
              to="/login"
              className="inline-flex items-center gap-2 text-white/40 hover:text-white transition-colors text-sm"
            >
              Lembrou sua senha? Fazer login
            </Link>
          </div>
        </div>
      </div>
    </div>
  );
}
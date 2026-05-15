import { useState } from "react";
import { useNavigate } from "react-router-dom"; // Importante
import { Loader2, Eye, EyeOff } from "lucide-react";
import { useAuthStore } from "../store/useAuthStore";
import FluxRFLogo from "../assets/FluxRFLogo.svg";

export default function Recover() {
  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [validationError, setValidationError] = useState("");

  // Pega as funções do store (resetPassword agora ignorará o token no mock)
  const { resetPassword, isLoading, error, clearError } = useAuthStore();
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (clearError) clearError();
    setValidationError("");

    if (password !== confirmPassword) {
      setValidationError("As senhas não coincidem.");
      return;
    }

    // Chamamos a função (passando null ou vazio para o token)
    const result = await resetPassword(null, password);
    
    // SOMENTE APÓS O CLIQUE E SUCESSO:
    if (result?.success) {
      navigate("/login");
    }
  };

  return (
    <div className="min-h-screen flex bg-black">
      <div className="hidden lg:flex w-1/2 relative items-center justify-center overflow-hidden border-r border-white/5">
        <div className="absolute inset-0 bg-black" />
        <div className="relative z-10">
          <img src={FluxRFLogo} alt="Flux" className="w-full max-w-xs" />
        </div>
      </div>

      <div className="flex-1 flex items-center justify-center px-8">
        <div className="w-full max-w-sm">
          <div className="mb-8">
            <h2 className="text-2xl font-semibold text-white">Redefinir senha</h2>
            <p className="text-white/40 text-sm mt-1">Crie uma nova senha forte para acessar sua conta.</p>
          </div>

          <form onSubmit={handleSubmit} className="space-y-5">
            <div className="space-y-1.5">
              <label className="text-white text-xs tracking-widest font-medium">Nova Senha</label>
              <div className="relative">
                <input
                  type={showPassword ? "text" : "password"}
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="Informe sua nova senha"
                  required
                  className="w-full bg-white/5 border border-white/10 rounded-xl px-4 py-3.5 text-white focus:border-violet-500/50 outline-none"
                />
                <button type="button" onClick={() => setShowPassword(!showPassword)} className="absolute right-4 top-1/2 -translate-y-1/2 text-white/20">
                  {showPassword ? <EyeOff size={16} /> : <Eye size={16} />}
                </button>
              </div>
            </div>

            <div className="space-y-1.5">
              <label className="text-white text-xs tracking-widest font-medium">Confirmar nova senha</label>
              <input
                type={showPassword ? "text" : "password"}
                value={confirmPassword}
                onChange={(e) => setConfirmPassword(e.target.value)}
                placeholder="Confirme sua nova senha"
                required
                className="w-full bg-white/5 border border-white/10 rounded-xl px-4 py-3.5 text-white focus:border-violet-500/50 outline-none"
              />
            </div>

            {(error || validationError) && (
              <p className="text-red-400 text-sm bg-red-500/10 p-3 rounded-lg border border-red-500/20">
                {error || validationError}
              </p>
            )}

            <button
              type="submit"
              disabled={isLoading}
              className="w-full bg-violet-600 hover:bg-violet-500 text-white font-semibold py-3.5 rounded-xl transition-all disabled:opacity-50 flex items-center justify-center gap-2 shadow-lg shadow-violet-600/20"
            >
              {isLoading ? <Loader2 className="animate-spin" size={18} /> : "Salvar nova senha"}
            </button>
          </form>
        </div>
      </div>
    </div>
  );
}
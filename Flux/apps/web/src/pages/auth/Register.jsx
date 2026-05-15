import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { Eye, EyeOff, Loader2 } from "lucide-react";
import { useAuthStore } from "../../store/useAuthStore";
import FluxRFLogo from "../../assets/FluxRFLogo.svg";

export default function Register() {
  const [form, setForm] = useState({
    name: "",
    email: "",
    phone: "",
    company: "",
    password: "",
    confirmPassword: "",
  });
  const [showPassword, setShowPassword] = useState(false);
  const [showConfirm, setShowConfirm] = useState(false);
  const [localError, setLocalError] = useState("");

  const { register, isLoading, error, clearError } = useAuthStore();
  const navigate = useNavigate();

  const handleChange = (e) => {
    setForm((prev) => ({ ...prev, [e.target.name]: e.target.value }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    clearError();
    setLocalError("");

    if (form.password !== form.confirmPassword) {
      setLocalError("As senhas não coincidem.");
      return;
    }
    if (form.password.length < 6) {
      setLocalError("A senha deve ter pelo menos 6 caracteres.");
      return;
    }

    const result = await register(form.name, form.email, form.password, {
      phone: form.phone,
      company: form.company,
    });
    if (result.success) navigate("/");
  };

  const displayError = localError || error;

  const inputClass =
    "w-full bg-white/4 border border-white/8 rounded-xl px-4 py-3.5 text-white text-sm placeholder-white/25 focus:outline-none focus:border-violet-500/50 focus:bg-white/6 transition-all duration-200";

  const fields = [
    { label: "Nome completo", name: "name", type: "text", placeholder: "Informe seu nome" },
    { label: "Email", name: "email", type: "email", placeholder: "Informe seu email" },
    { label: "Telefone", name: "phone", type: "tel", placeholder: "Informe seu telefone" },
    { label: "Empresa", name: "company", type: "text", placeholder: "Informe sua empresa" },
  ];

  return (
    <div className="min-h-screen flex bg-[#0a0a12]">

      {/* ── Lado esquerdo: logo ── */}
      <div className="hidden lg:flex w-1/2 relative items-center justify-center overflow-hidden">
        <div
          className="absolute inset-0"
          style={{
            background:
              "radial-gradient(ellipse 80% 80% at 30% 50%, #1a0a00 0%, #0a0a12 60%, #050510 100%)",
          }}
        />
        <div className="absolute top-1/3 left-1/3 w-72 h-72 rounded-full bg-violet-600/10 blur-3xl pointer-events-none" />
        <div className="absolute bottom-1/4 right-1/4 w-48 h-48 rounded-full bg-orange-500/5 blur-3xl pointer-events-none" />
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

      {/* ── Lado direito: formulário ── */}
      <div className="flex-1 flex items-center justify-center px-8 py-10 relative">
        <div
          className="absolute inset-0"
          style={{
            background:
              "radial-gradient(ellipse 60% 60% at 70% 50%, #110a00 0%, #0a0a12 70%)",
          }}
        />

        <div className="relative z-10 w-full max-w-sm">

          {/* Logo mobile */}
          <div className="flex justify-center mb-6 lg:hidden">
            <img src={FluxRFLogo} alt="Flux Reframe" className="w-48 object-contain" />
          </div>

          {/* Header */}
          <div className="mb-7 text-center">
            <h2 className="text-2xl font-bold text-violet-500 tracking-tight">
              Criar Conta
            </h2>
            <p className="text-white/45 text-sm mt-1">
              Insira seus dados para criar sua conta.
            </p>
          </div>

          <form onSubmit={handleSubmit} className="space-y-4">

            {/* Campos simples */}
            {fields.map(({ label, name, type, placeholder }) => (
              <div key={name} className="space-y-1.5">
                <label className="block text-white/70 text-sm font-medium">
                  {label}
                </label>
                <input
                  type={type}
                  name={name}
                  value={form[name]}
                  onChange={handleChange}
                  placeholder={placeholder}
                  required={name !== "phone"}
                  className={inputClass}
                />
              </div>
            ))}

            {/* Senha */}
            <div className="space-y-1.5">
              <label className="block text-white/70 text-sm font-medium">Senha</label>
              <div className="relative">
                <input
                  type={showPassword ? "text" : "password"}
                  name="password"
                  value={form.password}
                  onChange={handleChange}
                  placeholder="Informe sua senha"
                  required
                  className={`${inputClass} pr-12`}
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

            {/* Confirmar senha */}
            <div className="space-y-1.5">
              <label className="block text-white/70 text-sm font-medium">
                Confirmar Senha
              </label>
              <div className="relative">
                <input
                  type={showConfirm ? "text" : "password"}
                  name="confirmPassword"
                  value={form.confirmPassword}
                  onChange={handleChange}
                  placeholder="Informe sua senha"
                  required
                  className={`${inputClass} pr-12`}
                />
                <button
                  type="button"
                  onClick={() => setShowConfirm(!showConfirm)}
                  className="absolute right-4 top-1/2 -translate-y-1/2 text-white/25 hover:text-white/50 transition-colors"
                >
                  {showConfirm ? <EyeOff size={16} /> : <Eye size={16} />}
                </button>
              </div>
            </div>

            {/* Erro */}
            {displayError && (
              <div className="bg-red-500/8 border border-red-500/15 rounded-xl px-4 py-3">
                <p className="text-red-400 text-sm">{displayError}</p>
              </div>
            )}

            {/* Botão */}
            <button
              type="submit"
              disabled={isLoading}
              className="w-full bg-violet-500 hover:bg-violet-600 active:scale-[0.98] text-white text-sm font-bold py-3.5 rounded-xl uppercase tracking-widest transition-all duration-200 disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2 mt-1 shadow-lg shadow-violet-500/25"
            >
              {isLoading ? (
                <>
                  <Loader2 size={16} className="animate-spin" />
                  Criando conta...
                </>
              ) : (
                "Criar Conta"
              )}
            </button>
          </form>

          {/* Link login */}
          <p className="text-center text-white/35 text-sm mt-6">
            Já tem uma conta?{" "}
            <Link
              to="/login"
              className="text-white font-bold hover:text-violet-400 transition-colors"
            >
              Entrar
            </Link>
          </p>
        </div>
      </div>
    </div>
  );
}
import { useState, useRef } from "react";
import { Pencil, Loader2 } from "lucide-react";
import { useAuthStore } from "../store/useAuthStore";

export default function Profile() {
  const { user, updateProfile } = useAuthStore();

  const [email, setEmail] = useState(user?.email ?? "");
  const [phone, setPhone] = useState(user?.phone ?? "");
  const [password, setPassword] = useState("");
  const [isSaving, setIsSaving] = useState(false);
  const [saved, setSaved] = useState(false);
  const fileRef = useRef(null);

  const inputClass =
    "w-full rounded-xl px-4 py-3.5 text-sm focus:outline-none transition-all duration-200 text-white placeholder-white/25 focus:border-violet-500/50";

  const inputStyle = {
    background: "rgba(255,255,255,0.05)",
    border: "1px solid rgba(255,255,255,0.08)",
  };

  const handleSave = async () => {
    setIsSaving(true);
    await new Promise((r) => setTimeout(r, 800));
    updateProfile({ email, phone });
    setIsSaving(false);
    setSaved(true);
    setTimeout(() => setSaved(false), 2500);
  };

  // Troca avatar localmente (mock)
  const handleAvatarChange = (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    const url = URL.createObjectURL(file);
    updateProfile({ avatar: url });
  };

  return (
    <div className="px-4 py-6 max-w-md mx-auto flex flex-col gap-6">

      {/* ── Avatar + info ── */}
      <div className="flex flex-col items-center gap-1 pt-2">

        {/* Foto com botão de editar */}
        <div className="relative mb-3">
          <img
            src={user?.avatar}
            alt={user?.name}
            className="w-28 h-28 rounded-full object-cover border-4 border-white/10"
          />
          <button
            onClick={() => fileRef.current?.click()}
            className="absolute bottom-1 right-1 w-8 h-8 rounded-full flex items-center justify-center transition-all"
            style={{ background: "#FF5B00" }}
            aria-label="Editar foto"
          >
            <Pencil size={14} className="text-white" />
          </button>
          <input
            ref={fileRef}
            type="file"
            accept="image/*"
            className="hidden"
            onChange={handleAvatarChange}
          />
        </div>

        {/* Nome em laranja */}
        <h2 className="text-violet-500 text-xl font-bold">{user?.name}</h2>

        {/* Email e telefone em cinza */}
        <p className="text-white/45 text-sm">{user?.email}</p>
        {user?.phone && (
          <p className="text-white/45 text-sm">{user.phone}</p>
        )}
      </div>

      {/* ── Formulário ── */}
      <div className="flex flex-col gap-5">

        {/* Título seção */}
        <p className="text-white text-xs font-bold uppercase tracking-widest">
          Informações do Perfil
        </p>

        {/* Email */}
        <div className="flex flex-col gap-1.5">
          <label className="text-white/60 text-sm">Email do usuário</label>
          <input
            type="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            className={inputClass}
            style={{ ...inputStyle, color: "#FF5B00" }}
          />
        </div>

        {/* Telefone */}
        <div className="flex flex-col gap-1.5">
          <label className="text-white/60 text-sm">Telefone</label>
          <input
            type="tel"
            value={phone}
            onChange={(e) => setPhone(e.target.value)}
            placeholder="(00) 00000-0000"
            className={inputClass}
            style={{ ...inputStyle, color: "#FF5B00" }}
          />
        </div>

        {/* Senha */}
        <div className="flex flex-col gap-1.5">
          <label className="text-white/60 text-sm">Trocar senha</label>
          <input
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            placeholder="••••••••"
            className={inputClass}
            style={inputStyle}
          />
        </div>

        {/* Botão salvar */}
        <button
          onClick={handleSave}
          disabled={isSaving}
          className="w-full py-4 rounded-xl text-white text-sm font-bold uppercase tracking-widest transition-all active:scale-[0.98] disabled:opacity-60 flex items-center justify-center gap-2"
          style={{ background: "#FF5B00" }}
        >
          {isSaving ? (
            <>
              <Loader2 size={16} className="animate-spin" />
              Salvando...
            </>
          ) : saved ? (
            "✓ Salvo!"
          ) : (
            "Salvar"
          )}
        </button>
      </div>
    </div>
  );
}
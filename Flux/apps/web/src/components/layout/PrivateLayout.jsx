import { Outlet } from "react-router-dom";
import Topbar from "./Topbar";
import BottomNav from "./BottomNav";

export default function PrivateLayout() {
  return (
    <div className="min-h-screen bg-[#0d0d10] flex flex-col">
      {/* Header fixo no topo */}
      <Topbar />

      {/* Conteúdo principal — padding bottom para não ficar atrás do BottomNav */}
      <main className="flex-1 overflow-auto pb-28">
        <Outlet />
      </main>

      {/* Footer fixo no rodapé */}
      <BottomNav />
    </div>
  );
}
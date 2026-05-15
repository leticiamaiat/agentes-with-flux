import { Link } from "react-router-dom";
import { ChevronRight } from "lucide-react";
import { ImpactBadge, ModalityBadge, TagBadge } from "../ui/Badges";

export default function ContentCard({ post }) {
  return (
    <Link
      to={`/content/${post.id}`}
      className="block rounded-2xl p-4 transition-all active:scale-[0.98] hover:border-white/15"
      style={{
        background: "rgba(255,255,255,0.04)",
        border: "1px solid rgba(255,255,255,0.07)",
        textDecoration: "none",
      }}
    >
      {/* Título + seta */}
      <div className="flex items-start justify-between gap-3 mb-3">
        <h3 className="text-white text-sm font-semibold leading-snug flex-1">
          {post.title}
        </h3>
        <div
          className="w-7 h-7 rounded-full flex items-center justify-center flex-shrink-0 mt-0.5"
          style={{ background: "rgba(255,255,255,0.06)" }}
        >
          <ChevronRight size={14} className="text-white/50" />
        </div>
      </div>

      {/* Badges */}
      <div className="flex flex-wrap items-center gap-2">
        <ImpactBadge value={post.impact} />
        <ModalityBadge modality={post.modality} />
        {post.tags.map((tag) => (
          <TagBadge key={tag} label={tag} />
        ))}
      </div>
    </Link>
  );
}
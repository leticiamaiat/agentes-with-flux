export default function PostMeta({ publishedAt, readTime }) {
  return (
    <div
      className="flex items-center gap-2 px-4 py-3 rounded-xl"
      style={{
        background: "rgba(255,255,255,0.04)",
        border: "1px solid rgba(255,255,255,0.07)",
      }}
    >
      <p className="text-white/40 text-xs">
        Publicado {publishedAt} · {readTime}
      </p>
    </div>
  );
}

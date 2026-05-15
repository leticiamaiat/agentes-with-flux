export default function PostCover({ src, alt }) {
  return (
    <div className="relative w-full h-56 overflow-hidden mb-6">
      <img src={src} alt={alt} className="w-full h-full object-cover" />

      {/* Gradiente de saída */}
      <div
        className="absolute bottom-0 left-0 right-0 h-24 pointer-events-none"
        style={{
          background: "linear-gradient(to top, #0d0d10 0%, transparent 100%)",
        }}
      />


    </div>
  );
}

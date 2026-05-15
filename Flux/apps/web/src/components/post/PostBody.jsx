function InlineText({ text }) {
  const parts = text.split(/(\*\*.*?\*\*)/g);
  return (
    <>
      {parts.map((part, i) =>
        part.startsWith("**") && part.endsWith("**") ? (
          <strong key={i} className="text-white font-semibold">
            {part.slice(2, -2)}
          </strong>
        ) : (
          <span key={i}>{part}</span>
        )
      )}
    </>
  );
}

function renderLine(line, index) {
  if (!line.trim()) return <div key={index} className="h-1" />;

  if (line.startsWith("## "))
    return (
      <h2 key={index} className="text-white text-lg font-bold mt-2 leading-snug">
        {line.slice(3)}
      </h2>
    );

  if (line.startsWith("# "))
    return (
      <h1 key={index} className="text-white text-xl font-bold mt-2 leading-snug">
        {line.slice(2)}
      </h1>
    );

  if (line.startsWith("- "))
    return (
      <div key={index} className="flex items-start gap-2">
        <span className="text-[#FF5B00] mt-1.5 flex-shrink-0 text-xs">●</span>
        <p className="text-white/65 text-sm leading-relaxed">
          <InlineText text={line.slice(2)} />
        </p>
      </div>
    );

  return (
    <p key={index} className="text-white/65 text-sm leading-relaxed">
      <InlineText text={line} />
    </p>
  );
}

export default function PostBody({ content }) {
  const lines = content.trim().split("\n");

  return (
    <div className="flex flex-col gap-4">
      {lines.map((line, i) => renderLine(line, i))}
    </div>
  );
}
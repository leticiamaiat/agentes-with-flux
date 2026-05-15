import { useState } from "react";
import { Heart } from "lucide-react";

function formatCount(n) {
  if (n >= 1000) return `${(n / 1000).toFixed(1)}k`;
  return String(n);
}

export default function PostLikes({ initialCount = 0 }) {
  const [liked, setLiked] = useState(false);
  const [count, setCount] = useState(initialCount);

  const toggle = () => {
    setLiked((prev) => !prev);
    setCount((prev) => (liked ? prev - 1 : prev + 1));
  };

  return (
    <div className="flex items-center gap-2.5">
      <button
        onClick={toggle}
        aria-label={liked ? "Descurtir" : "Curtir"}
        className="transition-transform active:scale-90"
      >
        <Heart
          size={22}
          style={{
            color: liked ? "#FF5B00" : "rgba(255,255,255,0.3)",
            fill: liked ? "#FF5B00" : "none",
            transition: "color 0.2s, fill 0.2s",
          }}
        />
      </button>
      <span className="text-white/40 text-sm font-medium">
        {formatCount(count)}
      </span>
    </div>
  );
}
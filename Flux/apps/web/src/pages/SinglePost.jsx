import { useEffect, useState } from "react";
import { useParams, useNavigate } from "react-router-dom";
import { getIndicatorById } from "../services/indicatorsService";
import { ImpactBadge, TagBadge } from "../components/ui/Badges";
import PostCover from "../components/post/PostCover";
import PostMeta from "../components/post/PostMeta";
import PostBody from "../components/post/PostBody";
import PostLikes from "../components/post/PostLikes";

function PostNotFound() {
  const navigate = useNavigate();
  return (
    <div className="flex flex-col items-center justify-center min-h-[60vh] gap-3 px-4">
      <p className="text-white/30 text-sm">Conteúdo não encontrado.</p>
      <button
        onClick={() => navigate("/content")}
        className="text-sm font-semibold"
        style={{ color: "#FF5B00" }}
      >
        Voltar para conteúdos
      </button>
    </div>
  );
}

export default function SinglePost() {
  const { id } = useParams();
  const [post, setPost] = useState(null);
  const [isLoaded, setIsLoaded] = useState(false);

  useEffect(() => {
    let isMounted = true;

    getIndicatorById(id).then((data) => {
      if (isMounted) {
        setPost(data);
        setIsLoaded(true);
      }
    });

    return () => {
      isMounted = false;
    };
  }, [id]);

  if (!isLoaded) return null;
  if (!post) return <PostNotFound />;

  return (
    <div className="max-w-md mx-auto flex flex-col">
      <PostCover src={post.coverImage} alt={post.title} />

      <div className="px-4 pb-8 flex flex-col gap-5 -mt-2">

        {/* Badges */}
        <div className="flex flex-wrap items-center gap-2">
          <ImpactBadge value={post.impact} />
          {post.tags.map((tag) => (
            <TagBadge key={tag} label={tag} />
          ))}
        </div>

        {/* Título */}
        <h1 className="text-white text-2xl font-bold leading-tight">
          {post.title}
        </h1>

        <PostMeta publishedAt={post.publishedAt} readTime={post.readTime} />

        <PostBody content={post.content} />

        <div className="h-px bg-white/6 mt-2" />

        <PostLikes initialCount={post.likes} />
      </div>
    </div>
  );
}

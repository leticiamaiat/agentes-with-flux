import { useEffect, useState, useMemo } from "react";
import { Search, SlidersHorizontal, X } from "lucide-react";
import { getIndicators } from "../services/indicatorsService";
import ContentCard from "../components/cards/ContentCard";
import FilterModal from "../components/modals/FilterModal";

const EMPTY_FILTERS = { category: "", impact: 0 };

function ActiveFilterTag({ label, onRemove }) {
  return (
    <span
      className="flex items-center gap-1.5 text-xs font-medium px-3 py-1.5 rounded-full"
      style={{
        background: "rgba(255,255,255,0.06)",
        border: "1px solid rgba(255,255,255,0.12)",
        color: "rgba(255,255,255,0.7)",
      }}
    >
      {label}
      <button
        onClick={onRemove}
        className="text-white/40 hover:text-white/80 transition-colors"
        aria-label={`Remover filtro ${label}`}
      >
        <X size={12} />
      </button>
    </span>
  );
}

function EmptyState({ search }) {
  return (
    <div className="flex flex-col items-center justify-center py-16 gap-3">
      <Search size={32} className="text-white/15" />
      <p className="text-white/30 text-sm text-center">
        Nenhum conteúdo encontrado{search ? ` para "${search}"` : ""}
      </p>
    </div>
  );
}

export default function Content() {
  const [posts, setPosts] = useState([]);
  const [search, setSearch] = useState("");
  const [filters, setFilters] = useState(EMPTY_FILTERS);
  const [isFilterOpen, setIsFilterOpen] = useState(false);

  useEffect(() => {
    let isMounted = true;

    getIndicators().then((data) => {
      if (isMounted) setPosts(data);
    });

    return () => {
      isMounted = false;
    };
  }, []);

  const handleApplyFilters = (newFilters) => setFilters(newFilters);

  const handleClearFilter = (key) =>
    setFilters((prev) => ({ ...prev, [key]: EMPTY_FILTERS[key] }));

  const activeFilterTags = [
    filters.category && {
      key: "category",
      label: filters.category,
    },
    filters.impact > 0 && {
      key: "impact",
      label: `Impacto ${filters.impact}%`,
    },
  ].filter(Boolean);

  const filtered = useMemo(() => {
    return posts.filter((post) => {
      const matchSearch = post.title
        .toLowerCase()
        .includes(search.toLowerCase());

      const matchCategory = !filters.category || post.tags.includes(filters.category);

      const matchImpact = filters.impact === 0 || post.impact <= filters.impact;

      return matchSearch && matchCategory && matchImpact;
    });
  }, [posts, search, filters]);

  return (
    <>
      <div className="px-4 py-5 max-w-md mx-auto flex flex-col gap-5">

        {/* ── Título ── */}
        <h1 className="text-white text-xs font-bold uppercase tracking-widest">
          Conteúdos Recomendados
        </h1>

        {/* ── Search + Filtros ── */}
        <div className="flex items-center gap-3">
          <div
            className="flex-1 flex items-center gap-3 rounded-2xl px-4 py-3 transition-all"
            style={{
              background: "rgba(255,255,255,0.05)",
              border: "1px solid rgba(255,255,255,0.08)",
            }}
          >
            <Search size={16} className="text-white/30 flex-shrink-0" />
            <input
              type="text"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Pesquisar"
              className="flex-1 bg-transparent text-white text-sm placeholder-white/25 focus:outline-none"
            />
          </div>

          <button
            onClick={() => setIsFilterOpen(true)}
            className="flex items-center gap-2 px-4 py-3 rounded-2xl text-sm font-semibold flex-shrink-0 transition-all hover:opacity-80"
            style={{
              background:
                activeFilterTags.length > 0
                  ? "rgba(255,91,0,0.2)"
                  : "rgba(255,91,0,0.12)",
              border: "1px solid rgba(255,91,0,0.25)",
              color: "#FF5B00",
            }}
          >
            <SlidersHorizontal size={16} />
            Filtros
            {activeFilterTags.length > 0 && (
              <span
                className="w-5 h-5 rounded-full text-[10px] font-bold flex items-center justify-center text-white"
                style={{ background: "#FF5B00" }}
              >
                {activeFilterTags.length}
              </span>
            )}
          </button>
        </div>

        {/* ── Filtros ativos ── */}
        {activeFilterTags.length > 0 && (
          <div className="flex flex-col gap-2">
            <p className="text-white/35 text-xs">Filtrando por:</p>
            <div className="flex flex-wrap gap-2">
              {activeFilterTags.map(({ key, label }) => (
                <ActiveFilterTag
                  key={key}
                  label={label}
                  onRemove={() => handleClearFilter(key)}
                />
              ))}
            </div>
          </div>
        )}

        {/* ── Lista ── */}
        <div className="flex flex-col gap-3">
          {filtered.length > 0 ? (
            filtered.map((post) => <ContentCard key={post.id} post={post} />)
          ) : (
            <EmptyState search={search} />
          )}
        </div>
      </div>

      {/* ── Modal de filtros ── */}
      <FilterModal
        isOpen={isFilterOpen}
        onClose={() => setIsFilterOpen(false)}
        onApply={handleApplyFilters}
        initialFilters={filters}
      />
    </>
  );
}

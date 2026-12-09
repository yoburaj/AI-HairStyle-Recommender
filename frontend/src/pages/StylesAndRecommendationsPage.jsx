import { useEffect, useState } from "react";
import { useDispatch, useSelector } from "react-redux";
import { useNavigate } from "react-router-dom";
import { Check, Eye, Heart, Sparkles } from "lucide-react";
import axiosClient from "../api/axiosClient";
import {
  fetchAnalysisHistory,
  fetchFavorites,
  fetchHairstyles,
  fetchRecommendations,
  setCurrentAnalysis,
  setSelectedHairstyle,
  toggleFavoriteHairstyle,
} from "../store/aiSlice";

import {
  getHairstyleImageUrl,
  handleHairstyleImageError,
} from "../utils/hairstyleImages";

const CATEGORIES = [
  { key: "", label: "All Styles" },
  { key: "short", label: "Short" },
  { key: "medium", label: "Medium" },
  { key: "long", label: "Long" },
  { key: "fade", label: "Fade" },
  { key: "modern", label: "Modern" },
  { key: "classic", label: "Classic" },
  { key: "trending", label: "Trending" },
];

export default function StylesAndRecommendationsPage() {
  const dispatch = useDispatch();
  const navigate = useNavigate();
  const { currentAnalysis, history, recommendations, hairstyles, favorites, selectedHairstyle } =
    useSelector((state) => state.ai);
  const { user } = useSelector((state) => state.auth);
  const [activeCategory, setActiveCategory] = useState("");

  useEffect(() => {
    dispatch(fetchHairstyles(activeCategory ? { category: activeCategory } : {}));
  }, [dispatch, activeCategory]);

  useEffect(() => {
    if (user) {
      dispatch(fetchFavorites());
      dispatch(fetchAnalysisHistory());
    }
  }, [dispatch, user]);

  useEffect(() => {
    if (user && currentAnalysis?.id) {
      dispatch(fetchRecommendations(currentAnalysis.id));
    }
  }, [dispatch, user, currentAnalysis?.id]);

  const favoriteIds = new Set(favorites.map((f) => f.hairstyle_id));

  const handleSelectStyle = async (style, recommendationId = null) => {
    dispatch(setSelectedHairstyle(style));
    if (recommendationId && user) {
      await axiosClient.post(`/recommendations/${recommendationId}/select`);
    }
  };

  return (
    <div className="mx-auto max-w-7xl px-4 py-10 sm:px-6">
      {/* AI Recommendations Section */}
      {recommendations.length > 0 && (
        <section className="mb-14">
          <div className="mb-6 flex flex-wrap items-end justify-between gap-4">
            <div>
              <p className="text-xs font-semibold uppercase tracking-widest text-gold-dark">
                Personalized for your {currentAnalysis?.detected_face_shape} face shape
              </p>
              <h1 className="font-display text-3xl font-semibold text-obsidian">
                AI Recommended Hairstyles
              </h1>
            </div>
            {selectedHairstyle && (
              <button onClick={() => navigate("/book")} className="btn-gold">
                Book with "{selectedHairstyle.name}" →
              </button>
            )}
          </div>

          <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-3">
            {recommendations.map((rec) => {
              const style = rec.hairstyle;
              const isSelected = selectedHairstyle?.id === style.id;
              const isFav = favoriteIds.has(style.id);

              return (
                <div
                  key={rec.id}
                  className={`card-luxury flex h-full flex-col overflow-hidden transition ${
                    isSelected ? "ring-2 ring-gold" : ""
                  }`}
                >
                  <div className="relative h-64 w-full shrink-0 overflow-hidden bg-obsidian">
                    <img
                      src={getHairstyleImageUrl(style)}
                      alt={style.name}
                      onError={(e) => handleHairstyleImageError(e, style)}
                      className="h-full w-full object-cover object-top"
                    />
                    <span className="absolute left-3 top-3 rounded-full bg-obsidian/90 px-3 py-1 text-xs font-semibold text-gold">
                      #{rec.rank_order} • {Number(rec.match_score).toFixed(0)}% Match
                    </span>
                    {user && (
                      <button
                        type="button"
                        onClick={() =>
                          dispatch(
                            toggleFavoriteHairstyle({
                              hairstyleId: style.id,
                              isFavorited: isFav,
                              faceAnalysisId: currentAnalysis?.id,
                            })
                          )
                        }
                        className="absolute right-3 top-3 rounded-full bg-obsidian/80 p-2 text-white transition hover:text-gold"
                      >
                        <Heart className={`h-4 w-4 ${isFav ? "fill-gold text-gold" : ""}`} />
                      </button>
                    )}
                  </div>

                  <div className="flex flex-1 flex-col justify-between space-y-3 p-5">
                    <div className="space-y-3">
                      <div className="flex items-center justify-between gap-2">
                        <h3 className="font-display text-xl font-medium text-obsidian">
                          {style.name}
                        </h3>
                        <span className="shrink-0 rounded-md bg-ivory px-2.5 py-0.5 text-xs font-medium capitalize text-neutral-700">
                          {style.category}
                        </span>
                      </div>
                      <p className="text-sm text-neutral-600">{rec.explanation}</p>
                    </div>
                    <div className="flex flex-wrap gap-2 pt-2">
                      <button
                        type="button"
                        onClick={() => handleSelectStyle(style, rec.id)}
                        className={isSelected ? "btn-dark flex-1 text-xs" : "btn-gold flex-1 text-xs"}
                      >
                        <Check className="h-3.5 w-3.5" />
                        {isSelected ? "Selected" : "Select Style"}
                      </button>
                      <button
                        type="button"
                        onClick={() => {
                          handleSelectStyle(style, rec.id);
                          navigate("/preview");
                        }}
                        className="btn-outline-gold px-3 py-2 text-xs"
                      >
                        <Eye className="h-3.5 w-3.5" /> Preview
                      </button>
                    </div>
                  </div>
                </div>
              );
            })}
          </div>
        </section>
      )}

      {/* Full Hairstyle Catalogue */}
      <section>
        <div className="mb-6 flex flex-wrap items-center justify-between gap-4">
          <div>
            <p className="text-xs font-semibold uppercase tracking-widest text-gold-dark">
              Curated Lookbook
            </p>
            <h2 className="font-display text-2xl font-medium text-obsidian">Hairstyle Catalogue</h2>
          </div>

          <div className="flex flex-wrap gap-2">
            {CATEGORIES.map((cat) => (
              <button
                key={cat.key || "all"}
                type="button"
                onClick={() => setActiveCategory(cat.key)}
                className={`rounded-full px-4 py-1.5 text-xs font-semibold transition ${
                  activeCategory === cat.key
                    ? "bg-obsidian text-gold"
                    : "border border-neutral-300 bg-white text-neutral-700 hover:border-gold"
                }`}
              >
                {cat.label}
              </button>
            ))}
          </div>
        </div>

        <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
          {hairstyles.map((style) => {
            const isSelected = selectedHairstyle?.id === style.id;
            const isFav = favoriteIds.has(style.id);

            return (
              <div
                key={style.id}
                className={`card-luxury flex h-full flex-col overflow-hidden ${
                  isSelected ? "ring-2 ring-gold" : ""
                }`}
              >
                <div className="relative h-64 w-full shrink-0 overflow-hidden bg-obsidian">
                  <img
                    src={getHairstyleImageUrl(style)}
                    alt={style.name}
                    onError={(e) => handleHairstyleImageError(e, style)}
                    className="h-full w-full object-cover object-top"
                  />
                  {style.is_trending && (
                    <span className="absolute left-3 top-3 inline-flex items-center gap-1 rounded-full bg-gold px-2.5 py-0.5 text-[11px] font-bold text-obsidian">
                      <Sparkles className="h-3 w-3" /> Trending
                    </span>
                  )}
                  {user && (
                    <button
                      type="button"
                      onClick={() =>
                        dispatch(
                          toggleFavoriteHairstyle({
                            hairstyleId: style.id,
                            isFavorited: isFav,
                            faceAnalysisId: currentAnalysis?.id,
                          })
                        )
                      }
                      className="absolute right-3 top-3 rounded-full bg-obsidian/80 p-2 text-white transition hover:text-gold"
                    >
                      <Heart className={`h-4 w-4 ${isFav ? "fill-gold text-gold" : ""}`} />
                    </button>
                  )}
                </div>

                <div className="flex flex-1 flex-col justify-between p-5">
                  <div>
                    <div className="flex items-center justify-between gap-2">
                      <h3 className="font-display text-lg font-medium">{style.name}</h3>
                      <span className="text-xs font-medium capitalize text-neutral-500">
                        {style.hair_length} • {style.category}
                      </span>
                    </div>
                    <p className="mt-2 text-sm text-neutral-600">{style.description}</p>
                    <p className="mt-3 text-xs text-neutral-500">
                      <strong className="text-obsidian">Face Shapes:</strong>{" "}
                      {style.suitable_face_shapes.join(", ")}
                    </p>
                  </div>

                  <div className="mt-4 flex gap-2">
                    <button
                      type="button"
                      onClick={() => handleSelectStyle(style)}
                      className={isSelected ? "btn-dark flex-1 text-xs" : "btn-gold flex-1 text-xs"}
                    >
                      {isSelected ? "Selected for Booking" : "Choose Style"}
                    </button>
                    {user && (currentAnalysis || history.length > 0) && (
                      <button
                        type="button"
                        onClick={() => {
                          if (!currentAnalysis && history.length > 0) {
                            dispatch(setCurrentAnalysis(history[0]));
                          }
                          handleSelectStyle(style);
                          navigate("/preview");
                        }}
                        className="btn-outline-gold px-3 py-2 text-xs"
                      >
                        Preview
                      </button>
                    )}
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      </section>
    </div>
  );
}
